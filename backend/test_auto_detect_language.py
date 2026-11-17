"""
Verification script for Input Language Auto-Detection
Tests that questions in Hindi, Kannada, etc. return answers in their respective scripts,
both when language='auto' and when language='en' (default UI setting).
"""

import json
import re
import urllib.request

API_URL = "http://127.0.0.1:8000/api/chat"

def query_chat(payload):
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))

def has_devanagari(text):
    return len(re.findall(r"[\u0900-\u097F]", text)) >= 10

def has_kannada(text):
    return len(re.findall(r"[\u0C80-\u0CFF]", text)) >= 10

def main():
    print("=" * 60)
    print("TESTING INPUT LANGUAGE AUTO-DETECTION")
    print("=" * 60)

    # Test 1: Hindi query with language='auto'
    q_hi = "खराब सामान मिलने पर उपभोक्ता के क्या अधिकार हैं?"
    print(f"\n[Test 1] Hindi query with language='auto':\n  '{q_hi}'")
    res1 = query_chat({"query": q_hi, "language": "auto", "auto_detect": True})
    print(f"  Detected: {res1.get('detected_language')} | Target: {res1.get('language')}")
    print(f"  Answer preview: {res1.get('answer')[:120]}...")
    assert res1.get("language") == "hi", f"Expected language='hi', got {res1.get('language')}"
    assert has_devanagari(res1.get("answer")), "Answer should contain Devanagari text!"
    print("  PASS: Auto-detect correctly output in Hindi (Devanagari script)!")

    # Test 2: Hindi query with language='en' (user didn't change default UI selector)
    q_hi2 = "दुकानदार अगर खराब फोन वापस न ले तो क्या करें?"
    print(f"\n[Test 2] Hindi query with default language='en' (auto input matching):\n  '{q_hi2}'")
    res2 = query_chat({"query": q_hi2, "language": "en", "auto_detect": False})
    print(f"  Detected: {res2.get('detected_language')} | Target: {res2.get('language')}")
    print(f"  Answer preview: {res2.get('answer')[:120]}...")
    assert res2.get("language") == "hi", f"Expected language='hi', got {res2.get('language')}"
    assert has_devanagari(res2.get("answer")), "Answer should contain Devanagari text!"
    print("  PASS: Output correctly given in input Hindi language even when UI default was 'en'!")

    # Test 3: Kannada query with language='auto'
    q_kn = "ಗ್ರಾಹಕರಿಗೆ ದೋಷಯುಕ್ತ ಉತ್ಪನ್ನ ಸಿಕ್ಕರೆ ಏನು ಮಾಡಬೇಕು?"
    print(f"\n[Test 3] Kannada query with language='auto':\n  '{q_kn}'")
    res3 = query_chat({"query": q_kn, "language": "auto", "auto_detect": True})
    print(f"  Detected: {res3.get('detected_language')} | Target: {res3.get('language')}")
    print(f"  Answer preview: {res3.get('answer')[:120]}...")
    assert res3.get("language") == "kn", f"Expected language='kn', got {res3.get('language')}"
    assert has_kannada(res3.get("answer")), "Answer should contain Kannada script!"
    print("  PASS: Auto-detect correctly output in Kannada!")

    # Test 4: English query with language='auto'
    q_en = "What can a consumer do if an item is defective?"
    print(f"\n[Test 4] English query with language='auto':\n  '{q_en}'")
    res4 = query_chat({"query": q_en, "language": "auto", "auto_detect": True})
    print(f"  Detected: {res4.get('detected_language')} | Target: {res4.get('language')}")
    assert res4.get("language") == "en", f"Expected language='en', got {res4.get('language')}"
    print("  PASS: English query correctly returned in English!")

    print("\n" + "=" * 60)
    print("ALL AUTO-DETECTION LANGUAGE TESTS PASSED!")
    print("=" * 60)

if __name__ == "__main__":
    main()
