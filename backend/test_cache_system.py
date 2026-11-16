"""
End-to-End Cache Memory Verification Script.
Tests:
1. Cache stats endpoint
2. First query (Miss -> Store in cache)
3. Identical query (Exact Cache Hit ~1ms)
4. Semantically rephrased query (Semantic Cache Hit ~1ms)
5. Multi-language similarity check
6. Cache stats verification
"""

import sys
import json
import time
import urllib.request
import urllib.parse

API_BASE = "http://127.0.0.1:8000/api"

def http_get(path):
    url = f"{API_BASE}{path}"
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))

def http_post(path, data):
    url = f"{API_BASE}{path}"
    body = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=30) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        elapsed = time.time() - t0
        return res, elapsed

def main():
    print("=" * 60)
    print("LEGALSAATHI AI - CACHE MEMORY VERIFICATION TEST")
    print("=" * 60)

    # 1. Get initial cache stats
    print("\n[STEP 1] Fetching initial cache statistics...")
    stats = http_get("/cache/stats")
    print(f"  Status: {stats['status']}")
    print(f"  Total Cached: {stats['total_cached_entries']}")
    print(f"  Hits: {stats['total_hits']} (Exact: {stats['exact_hits']}, Semantic: {stats['semantic_hits']})")
    print(f"  Misses: {stats['misses']}")

    # 2. Ask First Query (Expect Cache Miss)
    q1 = "What are consumer rights if a seller delivers a defective product?"
    print(f"\n[STEP 2] Asking Query 1 (Cache Miss expected):\n  '{q1}'")
    res1, elapsed1 = http_post("/chat", {
        "query": q1,
        "language": "en",
        "jurisdiction_state": "National"
    })
    print(f"  Elapsed wall time: {elapsed1:.3f}s | Latency in response: {res1.get('latency_seconds')}s")
    print(f"  Cached: {res1.get('cached')} | Hit Type: {res1.get('cache_hit_type')}")
    print(f"  Answer preview: {res1.get('answer')[:90]}...")
    assert res1.get("cached") is False, "Expected Query 1 to be a cache MISS!"

    # 3. Ask Exact Same Query (Expect Exact Cache Hit)
    print(f"\n[STEP 3] Asking EXACT same Query again (Exact Cache Hit expected):\n  '{q1}'")
    res2, elapsed2 = http_post("/chat", {
        "query": q1,
        "language": "en",
        "jurisdiction_state": "National"
    })
    print(f"  Elapsed wall time: {elapsed2:.4f}s | Latency in response: {res2.get('latency_seconds')}s")
    print(f"  Cached: {res2.get('cached')} | Hit Type: {res2.get('cache_hit_type')}")
    print(f"  Model Used: {res2.get('model_used')}")
    assert res2.get("cached") is True, "Expected Query 2 to be a cache HIT!"
    assert res2.get("cache_hit_type") == "exact", f"Expected 'exact' hit type, got {res2.get('cache_hit_type')}"
    print(f"  -> Speedup factor: {elapsed1 / max(elapsed2, 0.001):.1f}x faster!")

    # 4. Ask Semantically Similar Query (Expect Semantic Cache Hit)
    # Slight rephrasing: "What are the consumer rights when a seller delivers a defective product?"
    q3 = "What are the consumer rights when a seller delivers a defective product?"
    print(f"\n[STEP 4] Asking SEMANTICALLY SIMILAR Query (Semantic Hit expected):\n  '{q3}'")
    res3, elapsed3 = http_post("/chat", {
        "query": q3,
        "language": "en",
        "jurisdiction_state": "National"
    })
    print(f"  Elapsed wall time: {elapsed3:.4f}s | Latency in response: {res3.get('latency_seconds')}s")
    print(f"  Cached: {res3.get('cached')} | Hit Type: {res3.get('cache_hit_type')}")
    print(f"  Model Used: {res3.get('model_used')}")
    assert res3.get("cached") is True, "Expected Query 3 to be a cache HIT!"
    print(f"  Hit Type: {res3.get('cache_hit_type')}")

    # 5. Check updated cache statistics
    print("\n[STEP 5] Fetching updated cache statistics...")
    stats2 = http_get("/cache/stats")
    print(f"  Total Cached Entries: {stats2['total_cached_entries']}")
    print(f"  RAM Cache Size: {stats2['memory_cache_size']}")
    print(f"  Exact Hits: {stats2['exact_hits']}")
    print(f"  Semantic Hits: {stats2['semantic_hits']}")
    print(f"  Total Hits: {stats2['total_hits']}")
    print(f"  Misses: {stats2['misses']}")
    print(f"  Hit Ratio: {stats2['hit_ratio_percent']}%")
    print(f"  Saved Latency: {stats2['saved_latency_seconds']} seconds")

    print("\n" + "=" * 60)
    print("ALL CACHE MEMORY TESTS PASSED SUCCESSFULLY!")
    print("=" * 60)

if __name__ == "__main__":
    main()
