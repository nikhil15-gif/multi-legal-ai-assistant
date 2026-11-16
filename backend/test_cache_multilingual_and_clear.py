"""
Multilingual & Persistence Cache Verification Test
"""

import json
import urllib.request

API_BASE = "http://127.0.0.1:8000/api"

def http_get(path):
    req = urllib.request.Request(f"{API_BASE}{path}")
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))

def http_post(path, data):
    req = urllib.request.Request(
        f"{API_BASE}{path}",
        data=json.dumps(data).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))

def main():
    print("Testing Multilingual Cache...")
    # Hindi Query 1
    q_hi = "खराब सामान मिलने पर उपभोक्ता के क्या अधिकार हैं?"
    res_hi1 = http_post("/chat", {"query": q_hi, "language": "hi"})
    print(f"Hindi Q1 Cached: {res_hi1.get('cached')} (Hit type: {res_hi1.get('cache_hit_type')})")
    assert res_hi1.get("cached") is False

    # Hindi Query 1 again (Exact Hit)
    res_hi2 = http_post("/chat", {"query": q_hi, "language": "hi"})
    print(f"Hindi Q1 Repeat Cached: {res_hi2.get('cached')} (Hit type: {res_hi2.get('cache_hit_type')})")
    assert res_hi2.get("cached") is True
    assert res_hi2.get("cache_hit_type") == "exact"

    # Hindi Similar Query (Semantic Hit)
    q_hi_sim = "खराब सामान मिलने पर उपभोक्ता के क्या अधिकार होते हैं?"
    res_hi3 = http_post("/chat", {"query": q_hi_sim, "language": "hi"})
    print(f"Hindi Similar Query Cached: {res_hi3.get('cached')} (Hit type: {res_hi3.get('cache_hit_type')})")
    assert res_hi3.get("cached") is True

    # Check Stats
    stats = http_get("/cache/stats")
    print(f"Total entries: {stats['total_cached_entries']}, Hits: {stats['total_hits']}, Exact: {stats['exact_hits']}, Semantic: {stats['semantic_hits']}")

    print("\nMultilingual Cache Verification: SUCCESS!")

if __name__ == "__main__":
    main()
