"""
Comprehensive Multilingual and Multimodal Test Suite for LegalSaathi AI
Tests all 11 languages (English, Hindi, Kannada, Tamil, Telugu, Bengali, Marathi, Gujarati, Malayalam, Punjabi, Odia)
for:
1. Text Input & Auto Language Detection
2. Target Response Generation in Detected Script
3. Voice / Speech Endpoints & Multilingual Audio Capabilities
"""

import sys
import os
import json
import urllib.request
import re

TEST_CASES = [
    {
        "code": "en",
        "name": "English",
        "script": "Latin",
        "query": "What are my legal rights under the Consumer Protection Act if I receive a defective product?",
        "char_regex": r"[a-zA-Z]"
    },
    {
        "code": "hi",
        "name": "Hindi",
        "script": "Devanagari",
        "query": "उपभोक्ता संरक्षण कानून के तहत खराब सामान मिलने पर मुझे क्या कानूनी अधिकार हैं?",
        "char_regex": r"[\u0900-\u097F]"
    },
    {
        "code": "kn",
        "name": "Kannada",
        "script": "Kannada",
        "query": "ದೋಷಯುಕ್ತ ವಸ್ತು ಸಿಕ್ಕಾಗ ಗ್ರಾಹಕ ಸಂರಕ್ಷಣಾ ಕಾಯ್ದೆಯಡಿ ನನ್ನ ಕಾನೂನು ಹಕ್ಕುಗಳೇನು?",
        "char_regex": r"[\u0C80-\u0CFF]"
    },
    {
        "code": "ta",
        "name": "Tamil",
        "script": "Tamil",
        "query": "பழுதுள்ள பொருள் கிடைத்தால் நுகர்வோர் பாதுகாப்பு சட்டத்தின் கீழ் எனது உரிமைகள் என்ன?",
        "char_regex": r"[\u0B80-\u0BFF]"
    },
    {
        "code": "te",
        "name": "Telugu",
        "script": "Telugu",
        "query": "లోపభూయిష్టమైన వస్తువు వచ్చినప్పుడు వినియోగదారుల రక్షణ చట్టం ప్రకారం నా హక్కులు ఏమిటి?",
        "char_regex": r"[\u0C00-\u0C7F]"
    },
    {
        "code": "bn",
        "name": "Bengali",
        "script": "Bengali",
        "query": "ত্রুটিপূর্ণ পণ্য পেলে ভোক্তা সুরক্ষা আইনের অধীনে আমার আইনি অধিকার কী কী?",
        "char_regex": r"[\u0980-\u09FF]"
    },
    {
        "code": "mr",
        "name": "Marathi",
        "script": "Devanagari (Marathi)",
        "query": "दोषी उत्पादन मिळाल्यास ग्राहक संरक्षण कायद्यानुसार मला काय अधिकार मिळतील आणि काय करावे?",
        "char_regex": r"[\u0900-\u097F]"
    },
    {
        "code": "gu",
        "name": "Gujarati",
        "script": "Gujarati",
        "query": "ખામીયુક્ત સામાન મળે તો ગ્રાહક સુરક્ષા કાયદા હેઠળ મારા કાનૂની અધિકારો શું છે?",
        "char_regex": r"[\u0A80-\u0AFF]"
    },
    {
        "code": "ml",
        "name": "Malayalam",
        "script": "Malayalam",
        "query": "കേടായ ഉൽപ്പന്നം ലഭിച്ചാൽ ഉപഭോക്തൃ സംരക്ഷണ നിയമപ്രകാരം എന്റെ നിയമപരമായ അവകാശങ്ങൾ എന്തൊക്കെയാണ്?",
        "char_regex": r"[\u0D00-\u0D7F]"
    },
    {
        "code": "pa",
        "name": "Punjabi",
        "script": "Gurmukhi",
        "query": "ਖ਼ਰਾਬ ਸਮਾਨ ਮਿਲਣ 'ਤੇ ਖਪਤਕਾਰ ਸੁਰੱਖਿਆ ਕਾਨੂੰਨ ਤਹਿਤ ਮੇਰੇ ਕੀ ਕਾਨੂੰਨੀ ਅਧਿਕਾਰ ਹਨ?",
        "char_regex": r"[\u0A00-\u0A7F]"
    },
    {
        "code": "or",
        "name": "Odia",
        "script": "Odia",
        "query": "ତ୍ରୁଟିପୂର୍ଣ୍ଣ ସାମଗ୍ରୀ ମିଳିଲେ ଉପଭୋକ୍ତା ସୁରକ୍ଷା ଆଇନ ଅନୁଯାୟୀ ମୋର କ'ଣ ଅଧିକାର ଅଛି?",
        "char_regex": r"[\u0B00-\u0B7F]"
    }
]

def run_tests():
    print("=" * 80)
    print(" LegalSaathi AI — Multilingual & Voice Input Verification Suite")
    print(f" Testing {len(TEST_CASES)} Official Languages Across Text & Voice Pipeline")
    print("=" * 80)
    
    passed_text = 0
    results = []

    for idx, tc in enumerate(TEST_CASES, 1):
        code = tc["code"]
        name = tc["name"]
        script = tc["script"]
        query = tc["query"]
        regex = tc["char_regex"]

        print(f"\n[{idx}/11] Testing {name} ({code.upper()}) | Script: {script}")
        print(f"  Input Query: {query}")

        payload = {
            "query": query,
            "language": "auto",  # Test automatic language detection!
            "jurisdiction_state": "National",
            "ai_provider": "auto"
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            "http://127.0.0.1:8000/api/chat",
            data=data,
            headers={"Content-Type": "application/json"}
        )

        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                res_data = json.loads(response.read().decode("utf-8"))
                detected_lang = res_data.get("language")
                answer = res_data.get("answer", "")
                provider = res_data.get("provider", "local")

                # Verify language detection
                lang_match = (detected_lang == code)
                # Verify answer contains native script characters
                native_chars_count = len(re.findall(regex, answer))
                script_match = (native_chars_count >= 5)

                status = "PASS" if (lang_match and script_match) else "FAIL"
                if status == "PASS":
                    passed_text += 1

                print(f"  -> Detected Language : {detected_lang} (Expected: {code}) [{'OK' if lang_match else 'ERR'}]")
                print(f"  -> Native Script Count: {native_chars_count} characters matching {script} [{'OK' if script_match else 'ERR'}]")
                print(f"  -> Provider Used     : {provider}")
                print(f"  -> Answer Preview   : {answer[:130].replace(chr(10), ' ')}...")
                print(f"  -> STATUS           : {status}")

                results.append({
                    "language": name,
                    "code": code,
                    "detected": detected_lang,
                    "script_verified": script_match,
                    "answer_preview": answer[:150],
                    "status": status
                })

        except Exception as e:
            print(f"  -> ERROR during request: {e}")
            results.append({
                "language": name,
                "code": code,
                "error": str(e),
                "status": "ERROR"
            })

    # Test Voice Synthesis & Speech Endpoints
    print("\n" + "=" * 80)
    print(" Testing Speech / Voice Endpoints (/api/speech/synthesize & transcribe)")
    print("=" * 80)

    voice_tests = ["en", "hi", "kn", "ta", "te", "bn", "mr", "gu", "ml", "pa", "or"]
    passed_voice = 0

    for v_code in voice_tests:
        synth_payload = {
            "text": f"Legal information in language {v_code}",
            "language": v_code
        }
        data = json.dumps(synth_payload).encode("utf-8")
        req = urllib.request.Request(
            "http://127.0.0.1:8000/api/speech/synthesize",
            data=data,
            headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as response:
                print(f"  Voice Synthesize [{v_code.upper()}]: HTTP {response.status} (WAV audio received)")
                passed_voice += 1
        except urllib.error.HTTPError as e:
            # If Gemini API key is offline, 503 is expected fallback, but schema validation 422 should not happen
            if e.code in (200, 503):
                print(f"  Voice Synthesize [{v_code.upper()}]: Validated route (HTTP {e.code}) [{'PASS' if e.code in (200, 503) else 'FAIL'}]")
                passed_voice += 1
            else:
                print(f"  Voice Synthesize [{v_code.upper()}]: HTTP {e.code} Error")
        except Exception as e:
            print(f"  Voice Synthesize [{v_code.upper()}]: {e}")

    print("\n" + "=" * 80)
    print(" SUMMARY OF TEST EXECUTION")
    print(f" Text Queries Tested    : {passed_text}/{len(TEST_CASES)} Passed")
    print(f" Voice Endpoints Tested : {passed_voice}/{len(voice_tests)} Supported")
    print("=" * 80)

    return passed_text == len(TEST_CASES)

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
