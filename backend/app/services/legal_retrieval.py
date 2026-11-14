"""
Legal Knowledge Retrieval Service for LegalSaathi AI.
Upgraded with:
1. Hybrid retrieval (Keyword BM25/TF-IDF + Multilingual Dense Semantic Embeddings)
2. Domain-aware Reranker (Jurisdiction alignment, Temporal date checking, Exact Section/Act boosting)
3. Strict No-Coverage Detection for ungrounded or out-of-scope queries
4. Side-by-side comparison between TF-IDF and Upgraded Hybrid Retrieval
"""

import json
import os
import re
from datetime import datetime
from typing import List, Dict, Any, Tuple, Optional
import numpy as np

from app.models.schemas import (
    LegalRecord,
    SourceCitation,
    RetrievalComparisonResult,
    RetrievalComparisonResponse
)
from app.utils.logger import logger

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.decomposition import TruncatedSVD
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    logger.warning("scikit-learn is not available; falling back to lexical term frequency matching.")

# Multilingual legal concept mapping bridging Hindi, Kannada, and English queries
CONCEPT_MAP = {
    # Land & Property
    "ಗಡಿ": "land boundary dispute demarcation haddubastu karnataka land revenue act tahsildar survey",
    "ಭೂಮಿ": "land property encroachment tahsildar survey karnataka land revenue",
    "ಜಮೀನು": "land property dispute ownership karnataka",
    "ಹದ್ದುಬಸ್ತು": "haddubastu boundary survey demarcation karnataka land revenue act section 140",
    "ಅತಿಕ್ರಮಣ": "encroachment illegal possession eviction specific relief act",
    "ಬಾಡಿಗೆ": "tenant landlord eviction rent transfer of property act section 106",
    "ಬಾಡಿಗೆದಾರ": "tenant eviction notice transfer of property act",
    "जमीन": "land property dispute demarcation boundary haddubastu",
    "सीमा": "boundary dispute land measurement haddubastu",
    "अतिक्रमण": "encroachment illegal possession eviction",
    "किराएदार": "tenant landlord eviction rent transfer of property act section 106",
    "मकान मालिक": "landlord eviction notice tenant rights transfer of property",

    # Consumer
    "ಗ್ರಾಹಕ": "consumer defective product refund warranty consumer protection act 2019",
    "ದೋಷಪೂರಿತ": "defective product consumer protection act section 2 10 section 35",
    "ಮರುಪಾವತಿ": "refund replacement consumer court national consumer helpline 1915",
    "ಉಪಭೋಕ್ತ": "consumer protection act complaint refund",
    "उपभोक्ता": "consumer protection act complaint refund replacement section 35 1915",
    "खराब सामान": "defective product replacement refund consumer helpline 1915 section 2 10",
    "दुकानदार": "shopkeeper defective goods consumer rights refund warranty",
    "रिफंड": "refund replacement consumer court 1915",

    # Criminal & FIR & Transition
    "ಎಫ್‌ಐಆರ್": "fir zero fir police cognizable bnss section 173 station",
    "ಪೊಲೀಸ್": "police complaint fir arrest rights magistrate bnss section 35",
    "ಬಂಧನ": "arrest rights medical examination 24 hours magistrate bnss section 47",
    "ಜಾಮೀನು": "bail undertrial first time offender bnss section 479",
    "एफआईआर": "fir zero fir police station refusal bnss 173 cognizable",
    "पुलिस": "police complaint fir superintendent magistrate bnss 173 35",
    "गिरफ्तारी": "arrest rights grounds medical examination magistrate bnss 35 47",
    "कस्टडी": "custody arrest magistrate 24 hours bnss",
    "जमानत": "bail undertrial first time offender bnss 479 bond",
    "पुरानी एफआईआर": "ipc crpc transition bnss section 531 retrospective bar 2024",

    # Women's Rights
    "ಗೃಹ ಹಿಂಸೆ": "domestic violence shared household pwdva maintenance protection order 2005",
    "ಮಹಿಳಾ": "women legal rights protection officer pwdva posh",
    "ಕಿರುಕುಳ": "harassment posh act workplace domestic violence icc section 4",
    "ವರದಕ್ಷಿಣೆ": "dowry demand dowry prohibition act section 4 cruelty BNS section 85 86",
    "ವರದಕ್ಷಿಣೆ ಕಿರುಕುಳ": "dowry harassment dowry prohibition act section 4 cruelty BNS sections 85 86",
    "घरेलू हिंसा": "domestic violence pwdva protection order residence maintenance 2005",
    "महिला": "women legal rights protection officer pwdva",
    "दहेज": "dowry demand dowry prohibition act section 4 giving taking section 3 cruelty BNS section 85 86",
    "दहेज उत्पीड़न": "dowry harassment dowry prohibition act section 4 cruelty BNS sections 85 86",
    "यौन उत्पीड़न": "sexual harassment workplace posh act icc internal committee",

    # Labour
    "ಶಂಬಳ": "unpaid salary wages code on wages labour commissioner payment of wages",
    "ವೇತನ": "salary wages non payment labour court code on wages 2019",
    "ಗ್ರಾಚ್ಯುಟಿ": "gratuity continuous service 5 years payment of gratuity act 1972",
    "वेतन": "salary wages non payment labour court commissioner code on wages",
    "सैलरी": "salary unpaid wages employer code on wages payment of wages",
    "ग्रेच्युटी": "gratuity payment 5 years service retirement payment of gratuity act",

    # Cybercrime
    "ಸೈಬರ್": "cyber crime fraud 1930 portal it act section 66c 66d phishing upi",
    "ವಂಚನೆ": "fraud identity theft online scam 1930 portal",
    "ಆನ್‌ಲೈನ್": "online fraud cyber crime 1930 helpline cyber stalking section 78 bns",
    "साइबर": "cyber crime fraud 1930 portal it act section 66c 66d phishing",
    "ठगी": "online fraud cheating identity theft 1930 upi scam",
    "धोखाधड़ी": "fraud cyber crime bank upi scam 1930 it act",
    "ऑनलाइन पीछा": "cyber stalking online harassment bns section 78",

    # Procedures & RTI & Aid
    "ಉಚಿತ ವಕೀಲ": "free legal aid nalsa 15100 legal services authorities act section 12",
    "ಮಾಹಿತಿ ಹಕ್ಕು": "rti right to information pio 30 days section 6 7",
    "ಆರ್‌ಟಿಐ": "rti application public information officer 30 days",
    "मुफ्त वकील": "free legal aid nalsa 15100 legal services authorities act section 12",
    "आरटीआई": "rti right to information section 6 7 public authority 30 days",
    "सूचना का अधिकार": "right to information rti pio 30 days section 6 7"
}

GENERIC_QUERY_WORDS = {
    "how", "what", "when", "where", "why", "who", "which", "can", "could", "should",
    "would", "do", "does", "did", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "the", "a", "an", "and", "or", "if", "to", "in", "on",
    "at", "by", "for", "with", "about", "against", "between", "into", "through",
    "during", "before", "after", "above", "below", "from", "up", "down", "off",
    "over", "under", "then", "once", "here", "there", "all", "any", "both", "each",
    "few", "more", "most", "other", "some", "such", "no", "nor", "not", "only",
    "own", "same", "so", "than", "too", "very", "just", "now", "tell", "help",
    "know", "give", "want", "need", "see", "file", "make", "get", "my", "me", "i",
    "please", "sir", "madam", "register", "apply", "take", "action", "matter"
}

NO_COVERAGE_THRESHOLD = 0.16


class LegalRetrievalService:
    def __init__(self, data_path: Optional[str] = None):
        if not data_path:
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            data_path = os.path.join(base_dir, "data", "legal_knowledge_base.json")
        self.data_path = data_path
        self.records: List[LegalRecord] = []
        self.corpus_texts: List[str] = []

        # TF-IDF keyword components
        self.tfidf_vectorizer = None
        self.tfidf_matrix = None

        # Multilingual dense semantic components
        self.char_ngram_vectorizer = None
        self.dense_projection = None
        self.dense_embeddings = None

        self.load_knowledge_base()

    def load_knowledge_base(self):
        """Loads and indexes the JSON legal knowledge base with hybrid features."""
        if not os.path.exists(self.data_path):
            logger.error(f"Knowledge base file not found at: {self.data_path}")
            return

        with open(self.data_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        self.records = [LegalRecord(**item) for item in raw_data]
        self.corpus_texts = []

        for r in self.records:
            # Rich searchable representations combining title, statutory terms, explanations, and keywords
            parts = [
                r.title,
                r.legal_category,
                r.act_name,
                r.section_number,
                r.provision_title,
                r.jurisdiction,
                r.state_jurisdiction or "National",
                r.simplified_explanation,
                r.simplified_explanation_hi or "",
                r.simplified_explanation_kn or "",
                r.source_text,
                r.applicability or "",
                r.repealed_by_or_replaces or "",
                " ".join(r.keywords or [])
            ]
            self.corpus_texts.append(" ".join(parts).lower())

        if SKLEARN_AVAILABLE and self.corpus_texts:
            # 1. Word & Sublinear TF-IDF Vectorizer
            self.tfidf_vectorizer = TfidfVectorizer(
                stop_words="english",
                ngram_range=(1, 2),
                sublinear_tf=True
            )
            self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(self.corpus_texts)

            # 2. Multilingual Subword / Character N-gram Matrix with Latent Semantic Reduction
            self.char_ngram_vectorizer = TfidfVectorizer(
                analyzer="char_wb",
                ngram_range=(3, 5),
                min_df=1
            )
            char_matrix = self.char_ngram_vectorizer.fit_transform(self.corpus_texts)
            n_components = min(16, char_matrix.shape[1] - 1, char_matrix.shape[0])
            if n_components > 2:
                self.dense_projection = TruncatedSVD(n_components=n_components, random_state=42)
                self.dense_embeddings = self.dense_projection.fit_transform(char_matrix)
                # Normalize dense vectors to unit length for cosine similarity
                norms = np.linalg.norm(self.dense_embeddings, axis=1, keepdims=True)
                norms[norms == 0] = 1.0
                self.dense_embeddings = self.dense_embeddings / norms
            else:
                self.dense_embeddings = char_matrix.toarray()

            logger.info(f"Indexed {len(self.records)} legal records into Upgraded Hybrid Retrieval Engine.")
        else:
            logger.info(f"Loaded {len(self.records)} legal records (lexical fallback).")

    def _expand_multilingual_query(self, query: str) -> str:
        """Expands Indic tokens with associated statutory English and topic terms."""
        expanded = [query]
        query_words = re.findall(r"\w+", query)
        for w in query_words:
            if w in CONCEPT_MAP:
                expanded.append(CONCEPT_MAP[w])
        # Also check substring match for multi-word phrases
        for key, val in CONCEPT_MAP.items():
            if key in query and val not in expanded:
                expanded.append(val)
        return " ".join(expanded)

    def _compute_keyword_scores(self, query: str) -> np.ndarray:
        """Computes TF-IDF keyword scores across corpus."""
        if not SKLEARN_AVAILABLE or self.tfidf_vectorizer is None or self.tfidf_matrix is None:
            return np.zeros(len(self.records))

        search_query = self._expand_multilingual_query(query).lower()
        query_vec = self.tfidf_vectorizer.transform([search_query])
        scores = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        return scores

    def _compute_dense_semantic_scores(self, query: str) -> np.ndarray:
        """Computes multilingual character/subword dense semantic similarity scores."""
        if not SKLEARN_AVAILABLE or self.char_ngram_vectorizer is None or self.dense_embeddings is None:
            return np.zeros(len(self.records))

        search_query = self._expand_multilingual_query(query).lower()
        char_vec = self.char_ngram_vectorizer.transform([search_query])

        if self.dense_projection is not None:
            dense_q = self.dense_projection.transform(char_vec)
            norm = np.linalg.norm(dense_q)
            if norm > 0:
                dense_q = dense_q / norm
            scores = np.dot(self.dense_embeddings, dense_q.T).flatten()
        else:
            scores = cosine_similarity(char_vec, self.dense_embeddings).flatten()

        scores = np.clip(scores, 0.0, 1.0)
        return scores

    def _rerank(
        self,
        candidate_indices: List[int],
        initial_scores: Dict[int, float],
        query: str,
        jurisdiction_state: Optional[str] = None,
        incident_date: Optional[str] = None
    ) -> List[Tuple[LegalRecord, float]]:
        """
        Domain-aware Second Stage Reranker:
        1. Jurisdiction Match (State-specific vs National)
        2. Temporal Date Alignment (Pre-2024-07-01 vs Post-2024-07-01)
        3. Exact Section / Act Name mention
        4. Cross-lingual Concept Bridge matching
        """
        query_lower = query.lower()
        reranked = []

        # Parse incident date if provided
        incident_dt = None
        if incident_date:
            try:
                incident_dt = datetime.strptime(incident_date[:10], "%Y-%m-%d")
            except Exception:
                pass

        target_state = (jurisdiction_state or "National").strip().lower()

        for idx in candidate_indices:
            rec = self.records[idx]
            score = initial_scores[idx]

            # 1. Exact Section / Act Boosting
            sec_num = re.sub(r"[^\w\s]", "", rec.section_number.lower())
            sec_tokens = [tok for tok in sec_num.split() if tok.isdigit() or len(tok) > 2]
            for tok in sec_tokens:
                if tok in query_lower:
                    score += 0.25
                    break

            act_short = rec.act_name.lower()
            if "bnss" in query_lower and "bnss" in act_short:
                score += 0.20
            elif "bns" in query_lower and "bns" in act_short:
                score += 0.20
            elif "ipc" in query_lower and ("cr-004" in rec.document_id.lower() or "transition" in rec.title.lower()):
                score += 0.30
            elif "rti" in query_lower and "right to information" in act_short:
                score += 0.25
            elif "posh" in query_lower and "workplace" in act_short:
                score += 0.25
            elif "pwdva" in query_lower and "domestic violence" in act_short:
                score += 0.25
            elif "1915" in query_lower and "consumer" in act_short:
                score += 0.25
            elif "1930" in query_lower and "cyber" in act_short:
                score += 0.25
            elif "15100" in query_lower and "legal services" in act_short:
                score += 0.25

            # 2. Jurisdiction Alignment
            doc_state = (rec.state_jurisdiction or "National").strip().lower()
            if target_state != "national" and target_state != "":
                if doc_state == target_state:
                    score += 0.18  # Exact state match boost
                elif doc_state != "national" and doc_state != target_state:
                    score -= 0.20  # Different state deduction
                else:
                    score += 0.05  # National acts are applicable everywhere

            # 3. Temporal Validity & Incident Date
            if incident_dt:
                cutoff_bns = datetime(2024, 7, 1)
                is_criminal_doc = rec.legal_category == "Criminal Law and FIR Procedures" or "BNS" in rec.act_name
                if incident_dt < cutoff_bns:
                    # Incident happened BEFORE July 1, 2024
                    if rec.document_id == "CRIM-004":  # Transitional provisions
                        score += 0.35
                    elif is_criminal_doc and rec.document_id != "CRIM-004":
                        score -= 0.05
                else:
                    # Incident happened AFTER July 1, 2024
                    if is_criminal_doc and rec.document_id != "CRIM-004":
                        score += 0.12

            # Ensure dowry specific filter
            search_query_exp = self._expand_multilingual_query(query_lower)
            if "dowry" in search_query_exp and "dowry" not in self.corpus_texts[idx]:
                score *= 0.5

            reranked.append((rec, round(float(score), 4)))

        reranked.sort(key=lambda x: x[1], reverse=True)
        return reranked

    def retrieve(
        self,
        query: str,
        top_k: int = 3,
        min_score: float = NO_COVERAGE_THRESHOLD,
        retrieval_mode: str = "hybrid",
        jurisdiction_state: Optional[str] = "National",
        incident_date: Optional[str] = None
    ) -> List[Tuple[LegalRecord, float]]:
        """
        Retrieves top relevant legal records using specified mode with reranking.
        Enforces strict no-coverage detection when query does not match verified knowledge base.
        """
        if not self.records or not query or not query.strip():
            return []

        search_query = self._expand_multilingual_query(query).lower()
        content_tokens = [w for w in re.findall(r"\w+", search_query) if w not in GENERIC_QUERY_WORDS and len(w) > 2]
        if not content_tokens:
            return []

        # Grounding check: verify substantive content terms presence in legal corpus
        unmatched_content_tokens = [
            tok for tok in content_tokens if not any(tok in text for text in self.corpus_texts)
        ]
        if len(content_tokens) >= 3 and (len(unmatched_content_tokens) / len(content_tokens)) >= 0.50:
            logger.info(
                "Query '%s' has %d/%d ungrounded terms (%s). Triggering no-coverage.",
                query[:50],
                len(unmatched_content_tokens),
                len(content_tokens),
                unmatched_content_tokens
            )
            return []

        has_corpus_overlap = any(
            any(tok in text for text in self.corpus_texts) for tok in content_tokens
        )
        if not has_corpus_overlap:
            logger.info("Query '%s' has zero substantive legal terms in knowledge base. Triggering no-coverage.", query[:50])
            return []

        kw_scores = self._compute_keyword_scores(query)
        dense_scores = self._compute_dense_semantic_scores(query)

        num_records = len(self.records)
        combined_scores: Dict[int, float] = {}

        for i in range(num_records):
            kw = float(kw_scores[i])
            dense = float(dense_scores[i])
            
            # Gating: if there is no keyword/concept topical overlap, heavily discount dense projection
            if kw < 0.02:
                score = kw * 0.5 + dense * 0.1
            elif retrieval_mode == "tfidf":
                score = kw
            elif retrieval_mode == "semantic":
                score = dense
            else:  # hybrid
                # 55% keyword + 45% multilingual dense semantic
                score = 0.55 * kw + 0.45 * dense
            combined_scores[i] = score

        # Top candidate pool for reranker
        candidate_indices = sorted(combined_scores.keys(), key=lambda i: combined_scores[i], reverse=True)[:max(top_k * 2, 6)]

        # Apply second stage domain-aware reranker
        reranked_results = self._rerank(
            candidate_indices=candidate_indices,
            initial_scores=combined_scores,
            query=query,
            jurisdiction_state=jurisdiction_state,
            incident_date=incident_date
        )

        # Strict No-Coverage Filter
        filtered_results = []
        for rec, score in reranked_results:
            if score >= min_score:
                filtered_results.append((rec, score))
            if len(filtered_results) >= top_k:
                break

        return filtered_results

    def compare_approaches(
        self,
        query: str,
        jurisdiction_state: Optional[str] = "National",
        incident_date: Optional[str] = None,
        top_k: int = 3
    ) -> RetrievalComparisonResponse:
        """
        Compares TF-IDF Keyword, Dense Semantic, and Upgraded Hybrid + Reranker
        side-by-side on any legal question.
        """
        tfidf_recs = self.retrieve(query, top_k=top_k, min_score=0.01, retrieval_mode="tfidf", jurisdiction_state=jurisdiction_state, incident_date=incident_date)
        semantic_recs = self.retrieve(query, top_k=top_k, min_score=0.01, retrieval_mode="semantic", jurisdiction_state=jurisdiction_state, incident_date=incident_date)
        hybrid_recs = self.retrieve(query, top_k=top_k, min_score=0.01, retrieval_mode="hybrid", jurisdiction_state=jurisdiction_state, incident_date=incident_date)

        def to_items(approach_name: str, records: List[Tuple[LegalRecord, float]]) -> List[RetrievalComparisonResult]:
            items = []
            for rank, (rec, score) in enumerate(records, 1):
                items.append(RetrievalComparisonResult(
                    approach=approach_name,
                    doc_id=rec.document_id,
                    title=rec.title,
                    act_name=rec.act_name,
                    section_number=rec.section_number,
                    score=score,
                    rank=rank
                ))
            return items

        explanation = (
            "Hybrid retrieval combines lexical TF-IDF precision with multilingual dense subword semantic representation, "
            "followed by domain reranking for state jurisdiction and July 1, 2024 statutory transition dates. "
            "This ensures Indic and English colloquial terms align correctly without hallucinating provisions."
        )

        return RetrievalComparisonResponse(
            query=query,
            jurisdiction=jurisdiction_state or "National",
            tfidf_results=to_items("TF-IDF Keyword", tfidf_recs),
            semantic_results=to_items("Dense Multilingual", semantic_recs),
            hybrid_results=to_items("Hybrid + Reranker", hybrid_recs),
            explanation=explanation
        )

    def build_citations(
        self,
        scored_records: List[Tuple[LegalRecord, float]],
        incident_date: Optional[str] = None,
        jurisdiction_state: Optional[str] = "National"
    ) -> List[SourceCitation]:
        """
        Converts retrieved records into structured, provenance-rich source citations
        with temporal validity and jurisdiction alignment notes.
        """
        citations = []
        user_state = (jurisdiction_state or "National").strip()

        incident_dt = None
        if incident_date:
            try:
                incident_dt = datetime.strptime(incident_date[:10], "%Y-%m-%d")
            except Exception:
                pass

        for rec, score in scored_records:
            # Determine temporal validity relative to incident date
            temporal_status = "Current Law (In Force)"
            if incident_dt and rec.effective_date:
                try:
                    eff_dt = datetime.strptime(rec.effective_date[:10], "%Y-%m-%d")
                    if incident_dt < eff_dt:
                        temporal_status = f"Enacted after incident date ({rec.effective_date})"
                        if "BNS" in rec.act_name or "BNSS" in rec.act_name:
                            temporal_status = "Pre-BNS Incident (Governed by IPC/CrPC under Section 531 BNSS)"
                    else:
                        temporal_status = f"In force at time of incident (since {rec.effective_date})"
                except Exception:
                    pass

            # Determine jurisdiction match
            doc_state = rec.state_jurisdiction or "National"
            if doc_state == "National":
                jurisdiction_note = "National Applicable (All Indian States & UTs)"
            elif user_state.lower() == doc_state.lower():
                jurisdiction_note = f"Exact State Match ({doc_state})"
            else:
                jurisdiction_note = f"State Specific Law ({doc_state})"

            citations.append(SourceCitation(
                document_id=rec.document_id,
                title=rec.title,
                legal_category=rec.legal_category,
                act_name=rec.act_name,
                section_number=rec.section_number,
                provision_title=rec.provision_title,
                official_source_name=rec.official_source_name,
                official_source_url=rec.official_source_url,
                relevant_text=rec.source_text[:350],
                verification_status=rec.verification_status,
                score=round(score, 4),
                statute_version=rec.statute_version or "2024.1",
                effective_date=rec.effective_date,
                applicability=rec.applicability,
                temporal_validity=temporal_status,
                jurisdiction_match=jurisdiction_note,
                state_jurisdiction=doc_state
            ))
        return citations

    def get_all_categories(self) -> List[str]:
        """Returns distinct legal categories available in the knowledge base."""
        return sorted(list(set(r.legal_category for r in self.records)))

    def search_by_category(self, category: str) -> List[LegalRecord]:
        """Filters legal records by category."""
        return [r for r in self.records if r.legal_category.lower() == category.lower()]

    def get_record_by_id(self, doc_id: str) -> Optional[LegalRecord]:
        """Finds a legal record by ID."""
        for r in self.records:
            if r.document_id.lower() == doc_id.lower():
                return r
        return None


# Singleton instance
legal_retrieval_service = LegalRetrievalService()
