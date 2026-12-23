"""
Semantic and Exact Cache Memory Service for LegalSaathi AI.
Provides dual-layer caching (in-memory LRU + persistent SQLite storage)
with exact matching and semantic/similarity matching for similar legal questions.
"""

import os
import re
import json
import time
import sqlite3
import unicodedata
from difflib import SequenceMatcher
from typing import Dict, Any, Optional, List, Tuple
from app.services.translation_service import translation_service
from app.utils.logger import logger

DB_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "data"))
DB_PATH = os.path.join(DB_DIR, "response_cache.db")

# Semantic match threshold (0.0 to 1.0)
# A threshold of 0.82 ensures high confidence in intent matching while allowing phrasing variations
SEMANTIC_SIMILARITY_THRESHOLD = 0.82


def normalize_query_text(text: str) -> str:
    """Normalizes query text for cache key matching across languages and scripts."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text.strip())
    # Remove excessive punctuation while keeping alphanumeric and Indic characters
    text = re.sub(r"[^\w\s\u0900-\u0D7F]", " ", text)
    # Collapse multiple whitespaces and convert Latin characters to lower
    tokens = text.lower().split()
    return " ".join(tokens)


def _make_serializable(obj: Any) -> Any:
    """Recursively converts Pydantic models and dataclasses into serializable dicts."""
    if hasattr(obj, "model_dump"):
        return _make_serializable(obj.model_dump())
    if hasattr(obj, "dict"):
        return _make_serializable(obj.dict())
    if isinstance(obj, dict):
        return {k: _make_serializable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [_make_serializable(item) for item in obj]
    return obj


class CacheMemoryService:
    def __init__(self, max_memory_entries: int = 500):
        self.max_memory_entries = max_memory_entries
        self.memory_cache: Dict[str, Dict[str, Any]] = {}
        # In-memory metrics
        self.exact_hits = 0
        self.semantic_hits = 0
        self.misses = 0
        self.total_saved_ms = 0.0

        self._init_db()
        self._load_warm_cache()

    def _init_db(self):
        """Initializes persistent SQLite database for cached legal responses."""
        os.makedirs(DB_DIR, exist_ok=True)
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS response_cache (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    cache_key TEXT UNIQUE NOT NULL,
                    query TEXT NOT NULL,
                    normalized_query TEXT NOT NULL,
                    language TEXT NOT NULL,
                    jurisdiction TEXT NOT NULL,
                    incident_date TEXT,
                    response_json TEXT NOT NULL,
                    hit_count INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_accessed TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_cache_key ON response_cache(cache_key)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_norm_query ON response_cache(normalized_query)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_lang_jur ON response_cache(language, jurisdiction)")

            conn.execute("""
                CREATE TABLE IF NOT EXISTS cache_metrics (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    total_queries INTEGER DEFAULT 0,
                    exact_hits INTEGER DEFAULT 0,
                    semantic_hits INTEGER DEFAULT 0,
                    misses INTEGER DEFAULT 0,
                    total_saved_ms REAL DEFAULT 0.0
                )
            """)
            conn.execute("""
                INSERT OR IGNORE INTO cache_metrics (id, total_queries, exact_hits, semantic_hits, misses, total_saved_ms)
                VALUES (1, 0, 0, 0, 0, 0.0)
            """)
            conn.commit()

    def _load_warm_cache(self):
        """Loads most recently accessed cache entries into RAM for sub-millisecond retrieval."""
        try:
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute("""
                    SELECT * FROM response_cache
                    ORDER BY last_accessed DESC
                    LIMIT ?
                """, (self.max_memory_entries,)).fetchall()

                for row in rows:
                    try:
                        resp_data = json.loads(row["response_json"])
                        self.memory_cache[row["cache_key"]] = {
                            "id": row["id"],
                            "query": row["query"],
                            "normalized_query": row["normalized_query"],
                            "language": row["language"],
                            "jurisdiction": row["jurisdiction"],
                            "incident_date": row["incident_date"],
                            "response": resp_data,
                            "hit_count": row["hit_count"],
                            "created_at": row["created_at"]
                        }
                    except Exception:
                        pass

                # Load metrics
                metric = conn.execute("SELECT * FROM cache_metrics WHERE id = 1").fetchone()
                if metric:
                    self.exact_hits = metric["exact_hits"]
                    self.semantic_hits = metric["semantic_hits"]
                    self.misses = metric["misses"]
                    self.total_saved_ms = metric["total_saved_ms"]

            logger.info("CacheMemoryService: Warm-loaded %d entries from database.", len(self.memory_cache))
        except Exception as e:
            logger.warning("CacheMemoryService warm load error: %s", e)

    def _generate_cache_key(self, normalized_query: str, language: str, jurisdiction: str, incident_date: Optional[str]) -> str:
        date_part = incident_date.strip() if incident_date else "none"
        jur_part = (jurisdiction or "National").strip().lower()
        lang_part = (language or "en").strip().lower()
        return f"{lang_part}:{jur_part}:{date_part}:{normalized_query}"

    def calculate_similarity(self, q1: str, q2: str) -> float:
        """
        Calculates similarity between two query strings using token overlap + SequenceMatcher.
        Robust across English and all Indic scripts.
        """
        if q1 == q2:
            return 1.0

        # SequenceMatcher ratio
        seq_ratio = SequenceMatcher(None, q1, q2).ratio()

        # Token Jaccard similarity
        tokens1 = set(q1.split())
        tokens2 = set(q2.split())
        if tokens1 and tokens2:
            intersection = len(tokens1 & tokens2)
            union = len(tokens1 | tokens2)
            jaccard = intersection / union if union else 0.0
        else:
            jaccard = 0.0

        # Weighted combination: 60% sequence matcher + 40% jaccard token overlap
        return (0.6 * seq_ratio) + (0.4 * jaccard)

    def get(
        self,
        query: str,
        language: str = "en",
        jurisdiction: str = "National",
        incident_date: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Checks cache memory for an exact or semantic match.
        Returns response dict with cache hit metadata, or None on cache miss.
        """
        norm_query = normalize_query_text(query)
        if not norm_query:
            return None

        target_lang = (language or "en").strip().lower()
        target_jur = (jurisdiction or "National").strip().lower()
        target_date = incident_date.strip() if incident_date else "none"

        exact_key = self._generate_cache_key(norm_query, language, jurisdiction, incident_date)

        def _is_valid_cached_entry(entry_res: Dict[str, Any]) -> bool:
            if not entry_res.get("sources"):
                return False
            ans = entry_res.get("answer", "")
            if len(ans.strip()) < 160:
                return False
            if target_lang == "en":
                return True
            return translation_service.answer_matches_language(ans, target_lang)

        # 1. Check In-Memory Exact Match
        if exact_key in self.memory_cache:
            entry = self.memory_cache[exact_key]
            res = dict(entry["response"])
            if not _is_valid_cached_entry(res):
                logger.warning("CacheMemory RAM hit rejected: stale, ungrounded, or mismatched '%s' entry.", target_lang)
            else:
                self.exact_hits += 1
                saved_ms = 1800.0  # Estimated average inference latency saved in ms
                self.total_saved_ms += saved_ms
                self._record_hit(entry["id"], exact_key, is_exact=True, saved_ms=saved_ms)
                logger.info("CacheMemory EXACT HIT [RAM]: '%s'", query[:40])
                res["cached"] = True
                res["hit_type"] = "exact"
                res["matched_query"] = entry["query"]
                res["similarity"] = 1.0
                res["latency_seconds"] = 0.001
                return res

        # 2. Check Database Exact Match (if not in RAM)
        db_hit = self._get_from_db_exact(exact_key)
        if db_hit:
            res = dict(db_hit["response"])
            if not _is_valid_cached_entry(res):
                logger.warning("CacheMemory DB hit rejected: stale, ungrounded, or mismatched '%s' entry.", target_lang)
            else:
                self.exact_hits += 1
                saved_ms = 1800.0
                self.total_saved_ms += saved_ms
                self._record_hit(db_hit["id"], exact_key, is_exact=True, saved_ms=saved_ms)
                # Add to RAM
                self._add_to_ram(exact_key, db_hit)
                logger.info("CacheMemory EXACT HIT [DB]: '%s'", query[:40])
                res["cached"] = True
                res["hit_type"] = "exact"
                res["matched_query"] = db_hit["query"]
                res["similarity"] = 1.0
                res["latency_seconds"] = 0.002
                return res

        # 3. Check Semantic / Similarity Match
        # Search among cached questions with matching language and jurisdiction
        best_match = None
        best_similarity = 0.0

        # Search RAM candidates first
        for key, entry in self.memory_cache.items():
            if (
                entry["language"] == target_lang
                and entry["jurisdiction"].lower() == target_jur
                and (entry["incident_date"] or "none") == target_date
            ):
                sim = self.calculate_similarity(norm_query, entry["normalized_query"])
                if sim > best_similarity:
                    best_similarity = sim
                    best_match = entry

        # If highest similarity meets threshold, treat as Semantic Hit
        if best_match and best_similarity >= SEMANTIC_SIMILARITY_THRESHOLD:
            res = dict(best_match["response"])
            if not _is_valid_cached_entry(res):
                logger.warning("CacheMemory semantic hit rejected: stale, ungrounded, or mismatched '%s' entry.", target_lang)
            else:
                self.semantic_hits += 1
                saved_ms = 1800.0
                self.total_saved_ms += saved_ms
                self._record_hit(best_match["id"], best_match.get("cache_key", exact_key), is_exact=False, saved_ms=saved_ms)
                logger.info(
                    "CacheMemory SEMANTIC HIT (sim=%.2f): '%s' -> '%s'",
                    best_similarity, query[:35], best_match['query'][:35]
                )
                res["cached"] = True
                res["hit_type"] = "semantic"
                res["matched_query"] = best_match["query"]
                res["similarity"] = round(best_similarity, 3)
                res["latency_seconds"] = 0.003
                return res

        # Cache Miss
        self.misses += 1
        self._record_miss()
        return None

    def set(
        self,
        query: str,
        language: str,
        jurisdiction: str,
        incident_date: Optional[str],
        response_data: Dict[str, Any]
    ):
        """Saves a query and its generated response into both in-memory and SQLite cache."""
        norm_query = normalize_query_text(query)
        if not norm_query or not response_data:
            return

        cache_key = self._generate_cache_key(norm_query, language, jurisdiction, incident_date)
        clean_data = _make_serializable(response_data)
        resp_json = json.dumps(clean_data, ensure_ascii=False)

        try:
            with sqlite3.connect(DB_PATH) as conn:
                cursor = conn.execute("""
                    INSERT INTO response_cache (
                        cache_key, query, normalized_query, language,
                        jurisdiction, incident_date, response_json, hit_count
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, 0)
                    ON CONFLICT(cache_key) DO UPDATE SET
                        response_json = excluded.response_json,
                        last_accessed = CURRENT_TIMESTAMP
                """, (
                    cache_key, query, norm_query, (language or "en").lower(),
                    jurisdiction or "National", incident_date, resp_json
                ))
                conn.commit()
                row_id = cursor.lastrowid

            # Save in RAM
            self._add_to_ram(cache_key, {
                "id": row_id,
                "query": query,
                "normalized_query": norm_query,
                "language": (language or "en").lower(),
                "jurisdiction": jurisdiction or "National",
                "incident_date": incident_date,
                "response": clean_data,
                "hit_count": 0,
                "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
            })

            logger.info("CacheMemory STORED: '%s' (Key: %s)", query[:40], cache_key[:30])
        except Exception as e:
            logger.warning("CacheMemory set error: %s", e)

    def _add_to_ram(self, key: str, data: Dict[str, Any]):
        if len(self.memory_cache) >= self.max_memory_entries:
            # Pop oldest item
            oldest_key = next(iter(self.memory_cache))
            del self.memory_cache[oldest_key]
        self.memory_cache[key] = data

    def _get_from_db_exact(self, cache_key: str) -> Optional[Dict[str, Any]]:
        try:
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute("""
                    SELECT * FROM response_cache WHERE cache_key = ?
                """, (cache_key,)).fetchone()
                if row:
                    return {
                        "id": row["id"],
                        "query": row["query"],
                        "normalized_query": row["normalized_query"],
                        "language": row["language"],
                        "jurisdiction": row["jurisdiction"],
                        "incident_date": row["incident_date"],
                        "response": json.loads(row["response_json"]),
                        "hit_count": row["hit_count"],
                        "created_at": row["created_at"]
                    }
        except Exception as e:
            logger.warning("DB exact cache lookup failed: %s", e)
        return None

    def _record_hit(self, row_id: Optional[int], cache_key: str, is_exact: bool, saved_ms: float):
        try:
            with sqlite3.connect(DB_PATH) as conn:
                if row_id:
                    conn.execute("""
                        UPDATE response_cache
                        SET hit_count = hit_count + 1, last_accessed = CURRENT_TIMESTAMP
                        WHERE id = ?
                    """, (row_id,))
                conn.execute("""
                    UPDATE cache_metrics
                    SET total_queries = total_queries + 1,
                        exact_hits = exact_hits + (CASE WHEN ? THEN 1 ELSE 0 END),
                        semantic_hits = semantic_hits + (CASE WHEN ? THEN 0 ELSE 1 END),
                        total_saved_ms = total_saved_ms + ?
                    WHERE id = 1
                """, (1 if is_exact else 0, 1 if is_exact else 0, saved_ms))
                conn.commit()
        except Exception:
            pass

    def _record_miss(self):
        try:
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute("""
                    UPDATE cache_metrics
                    SET total_queries = total_queries + 1,
                        misses = misses + 1
                    WHERE id = 1
                """)
                conn.commit()
        except Exception:
            pass

    def get_stats(self) -> Dict[str, Any]:
        """Returns statistics on cache performance, hit ratio, and saved latency."""
        total_hits = self.exact_hits + self.semantic_hits
        total_requests = total_hits + self.misses
        hit_ratio = round((total_hits / total_requests) * 100, 1) if total_requests else 0.0

        db_entries_count = 0
        try:
            with sqlite3.connect(DB_PATH) as conn:
                db_entries_count = conn.execute("SELECT COUNT(*) FROM response_cache").fetchone()[0]
        except Exception:
            db_entries_count = len(self.memory_cache)

        return {
            "status": "active",
            "total_cached_entries": db_entries_count,
            "memory_cache_size": len(self.memory_cache),
            "exact_hits": self.exact_hits,
            "semantic_hits": self.semantic_hits,
            "total_hits": total_hits,
            "misses": self.misses,
            "total_queries": total_requests,
            "hit_ratio_percent": hit_ratio,
            "saved_latency_seconds": round(self.total_saved_ms / 1000.0, 2),
            "semantic_similarity_threshold": SEMANTIC_SIMILARITY_THRESHOLD,
            "storage_path": DB_PATH
        }

    def clear(self) -> Dict[str, Any]:
        """Clears all in-memory and persistent database cache entries."""
        self.memory_cache.clear()
        self.exact_hits = 0
        self.semantic_hits = 0
        self.misses = 0
        self.total_saved_ms = 0.0

        try:
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute("DELETE FROM response_cache")
                conn.execute("""
                    UPDATE cache_metrics
                    SET total_queries = 0, exact_hits = 0, semantic_hits = 0, misses = 0, total_saved_ms = 0.0
                    WHERE id = 1
                """)
                conn.commit()
            return {"success": True, "message": "Cache memory cleared successfully."}
        except Exception as e:
            return {"success": False, "error": str(e)}


cache_service = CacheMemoryService()
