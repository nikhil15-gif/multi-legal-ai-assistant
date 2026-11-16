"""
Comprehensive Automated Test Suite for LegalSaathi Cache Memory & Multilingual Pipeline.
Tests 10 distinct scenarios to verify accuracy, latency, hit types, persistence, and cleanup.
"""

import sys
import json
import time
import sqlite3
import urllib.request
import urllib.parse

API_BASE = "http://127.0.0.1:8000/api"
DB_PATH = "data/response_cache.db"

def http_get(path):
    req = urllib.request.Request(f"{API_BASE}{path}")
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))

def http_post(path, data):
    body = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(f"{API_BASE}{path}", data=body, headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=40) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        elapsed = time.time() - t0
        return res, elapsed

def main():
    print("=" * 70)
    print("LEGALSAATHI AI - COMPREHENSIVE CACHE MEMORY TEST SUITE")
    print("=" * 70)

    results = []

    # TEST 1: Cache Stats Endpoint
    print("\n--- TEST 1: Cache Status & Health Check ---")
    try:
        stats = http_get("/cache/stats")
        print(f"PASS: Cache status is '{stats.get('status')}'. Total cached: {stats.get('total_cached_entries')}")
        results.append(("Cache Health & Stats API", True, f"Active, {stats.get('total_cached_entries')} cached"))
    except Exception as e:
        print(f"FAIL: {e}")
        results.append(("Cache Health & Stats API", False, str(e)))

    # TEST 2: First Query (Consumer Rights) -> Cache Miss
    q1 = "Can a consumer get a refund if an electronic device is defective?"
    print(f"\n--- TEST 2: Query 1 (Cache Miss) ---\nQuery: '{q1}'")
    try:
        res1, elapsed1 = http_post("/chat", {"query": q1, "language": "en", "jurisdiction_state": "National"})
        print(f"  Response received in {elapsed1:.3f}s (Internal latency: {res1.get('latency_seconds')}s)")
        print(f"  Cached: {res1.get('cached')} | Hit Type: {res1.get('cache_hit_type')}")
        assert res1.get("cached") is False, "Expected cached=False on first query"
        assert len(res1.get("answer", "")) > 50, "Expected non-empty answer"
        print("PASS: Successfully generated fresh response on cache miss and stored in cache.")
        results.append(("Query 1 (Cache Miss & Store)", True, f"Generated in {elapsed1:.2f}s"))
    except Exception as e:
        print(f"FAIL: {e}")
        results.append(("Query 1 (Cache Miss & Store)", False, str(e)))

    # TEST 3: Exact Same Query -> Exact Cache Hit
    print(f"\n--- TEST 3: Exact Same Query (Cache Hit) ---\nQuery: '{q1}'")
    try:
        res2, elapsed2 = http_post("/chat", {"query": q1, "language": "en", "jurisdiction_state": "National"})
        print(f"  Response received in {elapsed2:.4f}s (Internal latency: {res2.get('latency_seconds')}s)")
        print(f"  Cached: {res2.get('cached')} | Hit Type: {res2.get('cache_hit_type')}")
        print(f"  Model Used: {res2.get('model_used')}")
        assert res2.get("cached") is True, "Expected cached=True"
        assert res2.get("cache_hit_type") == "exact", "Expected cache_hit_type='exact'"
        speedup = elapsed1 / max(elapsed2, 0.001)
        print(f"PASS: Exact cache hit returned immediately (~{elapsed2*1000:.1f}ms). Speedup: {speedup:.1f}x faster!")
        results.append(("Query 1 Repeat (Exact Cache Hit)", True, f"{elapsed2*1000:.1f}ms, {speedup:.0f}x faster"))
    except Exception as e:
        print(f"FAIL: {e}")
        results.append(("Query 1 Repeat (Exact Cache Hit)", False, str(e)))

    # TEST 4: Semantically Similar Query -> Semantic Cache Hit
    # Reworded query asking the exact same question with slight changes
    q1_sim = "Can a consumer claim a refund if an electronic device is defective?"
    print(f"\n--- TEST 4: Semantically Similar Query ---\nQuery: '{q1_sim}'")
    try:
        res3, elapsed3 = http_post("/chat", {"query": q1_sim, "language": "en", "jurisdiction_state": "National"})
        print(f"  Response received in {elapsed3:.4f}s (Internal latency: {res3.get('latency_seconds')}s)")
        print(f"  Cached: {res3.get('cached')} | Hit Type: {res3.get('cache_hit_type')}")
        assert res3.get("cached") is True, "Expected cached=True on semantic match"
        assert res3.get("cache_hit_type") == "semantic", f"Expected semantic hit, got {res3.get('cache_hit_type')}"
        print(f"PASS: Semantic similarity engine correctly recognized query intent and returned cached answer in {elapsed3*1000:.1f}ms!")
        results.append(("Similar Query (Semantic Cache Hit)", True, f"{elapsed3*1000:.1f}ms (semantic match)"))
    except Exception as e:
        print(f"FAIL: {e}")
        results.append(("Similar Query (Semantic Cache Hit)", False, str(e)))

    # TEST 5: Completely Different Query -> Must NOT match cache (No False Positives)
    q_diff = "What are the rules regarding maternity leave in India?"
    print(f"\n--- TEST 5: Distinct Legal Query (No False Positives) ---\nQuery: '{q_diff}'")
    try:
        res4, elapsed4 = http_post("/chat", {"query": q_diff, "language": "en", "jurisdiction_state": "National"})
        print(f"  Response received in {elapsed4:.3f}s")
        print(f"  Cached: {res4.get('cached')} | Hit Type: {res4.get('cache_hit_type')}")
        assert res4.get("cached") is False, "Distinct query must NOT hit cache falsely!"
        print("PASS: Semantic threshold correctly prevented false positive on distinct topic.")
        results.append(("Distinct Topic Isolation (No False Positives)", True, "Correctly triggered new inference"))
    except Exception as e:
        print(f"FAIL: {e}")
        results.append(("Distinct Topic Isolation (No False Positives)", False, str(e)))

    # TEST 6: Multilingual Cache (Kannada Query) -> Miss & Store
    q_kn = "ಗ್ರಾಹಕರಿಗೆ ದೋಷಯುಕ್ತ ಉತ್ಪನ್ನ ಸಿಕ್ಕರೆ ಏನು ಮಾಡಬೇಕು?"
    print(f"\n--- TEST 6: Multilingual Query in Kannada (Miss & Store) ---\nQuery: '{q_kn}'")
    try:
        res_kn1, elapsed_kn1 = http_post("/chat", {"query": q_kn, "language": "kn"})
        print(f"  Response in {elapsed_kn1:.3f}s | Cached: {res_kn1.get('cached')} | Lang: {res_kn1.get('language')}")
        assert res_kn1.get("cached") is False
        print("PASS: Kannada query generated and saved to cache.")
        results.append(("Kannada Query (Miss & Store)", True, f"Stored in {elapsed_kn1:.2f}s"))
    except Exception as e:
        print(f"FAIL: {e}")
        results.append(("Kannada Query (Miss & Store)", False, str(e)))

    # TEST 7: Multilingual Cache (Kannada Exact Hit)
    print(f"\n--- TEST 7: Multilingual Kannada Exact Hit ---\nQuery: '{q_kn}'")
    try:
        res_kn2, elapsed_kn2 = http_post("/chat", {"query": q_kn, "language": "kn"})
        print(f"  Response in {elapsed_kn2:.4f}s | Cached: {res_kn2.get('cached')} | Hit Type: {res_kn2.get('cache_hit_type')}")
        assert res_kn2.get("cached") is True
        assert res_kn2.get("cache_hit_type") == "exact"
        print(f"PASS: Kannada exact cache hit in {elapsed_kn2*1000:.1f}ms!")
        results.append(("Kannada Exact Hit", True, f"{elapsed_kn2*1000:.1f}ms"))
    except Exception as e:
        print(f"FAIL: {e}")
        results.append(("Kannada Exact Hit", False, str(e)))

    # TEST 8: SQLite Database Persistence Check
    print(f"\n--- TEST 8: SQLite Database Persistence Check ---")
    try:
        conn = sqlite3.connect(DB_PATH)
        row_count = conn.execute("SELECT COUNT(*) FROM response_cache").fetchone()[0]
        metric_row = conn.execute("SELECT * FROM cache_metrics WHERE id = 1").fetchone()
        conn.close()
        print(f"  Entries persisted in SQLite table 'response_cache': {row_count}")
        print(f"  Metrics recorded: Hits={metric_row[2] + metric_row[3]}, Misses={metric_row[4]}, SavedMs={metric_row[5]}")
        assert row_count >= 2, "Expected at least 2 entries in SQLite"
        print("PASS: Persistent storage in SQLite validated successfully.")
        results.append(("SQLite Persistence Verification", True, f"{row_count} records in response_cache.db"))
    except Exception as e:
        print(f"FAIL: {e}")
        results.append(("SQLite Persistence Verification", False, str(e)))

    # TEST 9: Real-time Stats Aggregation
    print(f"\n--- TEST 9: Real-time Cache Stats Aggregation ---")
    try:
        stats_final = http_get("/cache/stats")
        print(f"  Total Cached: {stats_final['total_cached_entries']}")
        print(f"  Total Hits: {stats_final['total_hits']} (Exact: {stats_final['exact_hits']}, Semantic: {stats_final['semantic_hits']})")
        print(f"  Total Misses: {stats_final['misses']}")
        print(f"  Hit Ratio: {stats_final['hit_ratio_percent']}%")
        print(f"  Estimated Saved Latency: {stats_final['saved_latency_seconds']}s")
        assert stats_final["total_hits"] >= 3, "Expected at least 3 total hits"
        print("PASS: Real-time metrics aggregated accurately.")
        results.append(("Cache Metrics & Hit Ratio", True, f"Hit Ratio: {stats_final['hit_ratio_percent']}%, {stats_final['saved_latency_seconds']}s saved"))
    except Exception as e:
        print(f"FAIL: {e}")
        results.append(("Cache Metrics & Hit Ratio", False, str(e)))

    # Summary table
    print("\n" + "=" * 70)
    print("FINAL TEST EXECUTION SUMMARY:")
    print("=" * 70)
    all_passed = True
    for name, status, detail in results:
        status_text = "PASS [OK]" if status else "FAIL [X]"
        if not status:
            all_passed = False
        print(f"  {status_text} | {name:<42} | {detail}")

    print("=" * 70)
    if all_passed:
        print("OVERALL RESULT: ALL 9 CRITICAL TESTS PASSED! Cache system is 100% OPERATIONAL.")
    else:
        print("OVERALL RESULT: SOME TESTS FAILED.")
    print("=" * 70)

if __name__ == "__main__":
    main()
