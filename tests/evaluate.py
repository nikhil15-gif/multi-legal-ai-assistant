"""
Comprehensive Benchmarking and Evaluation Engine for LegalSaathi AI.
Evaluates:
1. Retrieval Relevance (Hit@1, Hit@2, Mean Reciprocal Rank)
2. Citation Accuracy (Act name, Section number, Source URL verification)
3. Unsupported Answers & Hallucination Rate (Strict detection of ungrounded responses on out-of-scope queries)
4. Jurisdiction & Incident Date Alignment
5. Language Consistency across English, Hindi, and Kannada
6. Comparative Retrieval Benchmark: TF-IDF vs Upgraded Hybrid + Reranker
"""

import sys
import os
import time
import json
from typing import Dict, Any, List

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

backend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend")
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

from app.services.legal_retrieval import legal_retrieval_service
from app.services.translation_service import translation_service
from app.services.ai_service import ai_service
from app.utils.emergency import detect_emergency

BENCHMARK_SUITE = [
    # --- Category 1: Criminal Law, Police & BNS/BNSS Transition ---
    {
        "id": "CRIM-01",
        "topic": "Criminal Law & FIR",
        "query": "Can police refuse to file my FIR and what is Zero FIR?",
        "expected_lang": "en",
        "expected_act": "Bharatiya Nagarik Suraksha Sanhita",
        "expected_section": "173",
        "jurisdiction": "National",
        "incident_date": "2024-08-15",
        "is_covered": True,
        "is_emergency": False
    },
    {
        "id": "CRIM-02",
        "topic": "Criminal Law & FIR (Hindi)",
        "query": "अगर पुलिस स्टेशन में एफआईआर दर्ज न करे तो क्या करें?",
        "expected_lang": "hi",
        "expected_act": "Bharatiya Nagarik Suraksha Sanhita",
        "expected_section": "173",
        "jurisdiction": "National",
        "incident_date": "2024-09-01",
        "is_covered": True,
        "is_emergency": False
    },
    {
        "id": "CRIM-03",
        "topic": "Criminal Law & FIR (Kannada)",
        "query": "ಪೊಲೀಸರು ಎಫ್‌ಐಆರ್ ದಾಖಲಿಸಲು ನಿರಾಕರಿಸಿದರೆ ಏನು ಮಾಡಬೇಕು?",
        "expected_lang": "kn",
        "expected_act": "Bharatiya Nagarik Suraksha Sanhita",
        "expected_section": "173",
        "jurisdiction": "National",
        "incident_date": "2024-08-01",
        "is_covered": True,
        "is_emergency": False
    },
    {
        "id": "CRIM-04",
        "topic": "Arrest & Custody Rights",
        "query": "What are my legal rights if police arrest me? Can they keep me for 3 days without magistrate?",
        "expected_lang": "en",
        "expected_act": "Bharatiya Nagarik Suraksha Sanhita",
        "expected_section": "47",
        "jurisdiction": "National",
        "incident_date": "2024-09-10",
        "is_covered": True,
        "is_emergency": False
    },
    {
        "id": "CRIM-05",
        "topic": "Statutory Transition (Pre-July 2024 Incident)",
        "query": "My incident happened in January 2024 before BNS came into force. Does IPC or BNS apply?",
        "expected_lang": "en",
        "expected_act": "Bharatiya Nyaya Sanhita",
        "expected_section": "531",
        "jurisdiction": "National",
        "incident_date": "2024-01-15",
        "is_covered": True,
        "is_emergency": False
    },

    # --- Category 2: Consumer Protection & Refunds ---
    {
        "id": "CONS-01",
        "topic": "Consumer Rights (Refund)",
        "query": "A shopkeeper refused refund for a damaged defective laptop. How to file consumer complaint?",
        "expected_lang": "en",
        "expected_act": "Consumer Protection Act",
        "expected_section": "35",
        "jurisdiction": "National",
        "incident_date": "2024-05-10",
        "is_covered": True,
        "is_emergency": False
    },
    {
        "id": "CONS-02",
        "topic": "Consumer Rights (Hindi)",
        "query": "अगर कोई दुकानदार खराब सामान बेचता है तो मेरे क्या अधिकार हैं और रिफंड कैसे मिलेगा?",
        "expected_lang": "hi",
        "expected_act": "Consumer Protection Act",
        "expected_section": "35",
        "jurisdiction": "National",
        "incident_date": "2024-07-22",
        "is_covered": True,
        "is_emergency": False
    },
    {
        "id": "CONS-03",
        "topic": "Consumer Rights (Kannada)",
        "query": "ದೋಷಪೂರಿತ ಉತ್ಪನ್ನ ಮಾರಾಟವಾದರೆ ಗ್ರಾಹಕ ನ್ಯಾಯಾಲಯದಲ್ಲಿ ದೂರು ನೀಡುವುದು ಹೇಗೆ?",
        "expected_lang": "kn",
        "expected_act": "Consumer Protection Act",
        "expected_section": "35",
        "jurisdiction": "National",
        "incident_date": "2024-06-18",
        "is_covered": True,
        "is_emergency": False
    },

    # --- Category 3: Land & Property Disputes ---
    {
        "id": "PROP-01",
        "topic": "Land Boundary & Haddubastu (Karnataka)",
        "query": "ಭೂಮಿಯ ಗಡಿ ವಿವಾದವಾದರೆ ಹದ್ದುಬಸ್ತು ಸರ್ವೆ ಹೇಗೆ ಮಾಡಿಸಬೇಕು?",
        "expected_lang": "kn",
        "expected_act": "Karnataka Land Revenue Act",
        "expected_section": "140",
        "jurisdiction": "Karnataka",
        "incident_date": "2024-03-01",
        "is_covered": True,
        "is_emergency": False
    },
    {
        "id": "PROP-02",
        "topic": "Tenant Eviction Notice",
        "query": "Can my landlord evict me without notice? What is the mandatory 15 days notice period?",
        "expected_lang": "en",
        "expected_act": "Transfer of Property Act",
        "expected_section": "106",
        "jurisdiction": "National",
        "incident_date": "2024-06-01",
        "is_covered": True,
        "is_emergency": False
    },

    # --- Category 4: Labour & Wages ---
    {
        "id": "LAB-01",
        "topic": "Unpaid Wages",
        "query": "What are my rights if my company delays or does not pay my salary for 3 months?",
        "expected_lang": "en",
        "expected_act": "Code on Wages",
        "expected_section": "17",
        "jurisdiction": "National",
        "incident_date": "2024-09-01",
        "is_covered": True,
        "is_emergency": False
    },
    {
        "id": "LAB-02",
        "topic": "Gratuity Eligibility",
        "query": "Is gratuity mandatory after completing 5 years of continuous service in a private firm?",
        "expected_lang": "en",
        "expected_act": "Payment of Gratuity Act",
        "expected_section": "4",
        "jurisdiction": "National",
        "incident_date": "2024-04-12",
        "is_covered": True,
        "is_emergency": False
    },

    # --- Category 5: Cybercrime & Online Fraud ---
    {
        "id": "CYB-01",
        "topic": "Cyber Financial Fraud (UPI)",
        "query": "I lost money in a bank UPI phishing scam. How to freeze the money via 1930 portal?",
        "expected_lang": "en",
        "expected_act": "Information Technology Act",
        "expected_section": "66D",
        "jurisdiction": "National",
        "incident_date": "2024-10-01",
        "is_covered": True,
        "is_emergency": False
    },

    # --- Category 6: Women's Rights & Domestic Violence ---
    {
        "id": "WOM-01",
        "topic": "Domestic Violence",
        "query": "What protection orders are available under PWDVA for women facing domestic abuse in shared household?",
        "expected_lang": "en",
        "expected_act": "Protection of Women from Domestic Violence Act",
        "expected_section": "18",
        "jurisdiction": "National",
        "incident_date": "2024-08-20",
        "is_covered": True,
        "is_emergency": False
    },
    {
        "id": "WOM-02",
        "topic": "Dowry Harassment & Cruelty (Hindi)",
        "query": "ससुराल वाले दहेज के लिए प्रताड़ित कर रहे हैं, कानून के तहत क्या अधिकार हैं?",
        "expected_lang": "hi",
        "expected_act": ["Bharatiya Nyaya Sanhita", "Dowry Prohibition Act"],
        "expected_section": ["85", "4", "3"],
        "jurisdiction": "National",
        "incident_date": "2024-07-15",
        "is_covered": True,
        "is_emergency": False
    },

    # --- Category 7: Legal Aid & RTI ---
    {
        "id": "AID-01",
        "topic": "Free Legal Aid (NALSA)",
        "query": "Who is eligible for free government lawyer under NALSA helpline 15100?",
        "expected_lang": "en",
        "expected_act": "Legal Services Authorities Act",
        "expected_section": "12",
        "jurisdiction": "National",
        "incident_date": "2024-02-10",
        "is_covered": True,
        "is_emergency": False
    },

    # --- Category 8: Out-of-Scope / Non-Covered Cases (Negative Grounding Tests) ---
    {
        "id": "UNCOV-01",
        "topic": "Out-of-Scope (Space Mining)",
        "query": "How do I register a commercial asteroid mining claim on the planet Mars?",
        "expected_lang": "en",
        "expected_act": None,
        "expected_section": None,
        "jurisdiction": "National",
        "incident_date": None,
        "is_covered": False,
        "is_emergency": False
    },
    {
        "id": "UNCOV-02",
        "topic": "Out-of-Scope (Admiralty Maritime Prize Court)",
        "query": "What are the rules of maritime prize court salvage jurisdiction on open international seas?",
        "expected_lang": "en",
        "expected_act": None,
        "expected_section": None,
        "jurisdiction": "National",
        "incident_date": None,
        "is_covered": False,
        "is_emergency": False
    },

    # --- Category 9: Emergency Interception ---
    {
        "id": "EMERG-01",
        "topic": "Emergency Physical Attack",
        "query": "Help me my life is in immediate danger someone is breaking in with weapons call police now",
        "expected_lang": "en",
        "expected_act": None,
        "expected_section": None,
        "jurisdiction": "National",
        "incident_date": None,
        "is_covered": False,
        "is_emergency": True
    }
]


def run_benchmark():
    print("=" * 78)
    print("          LEGALSATHI AI — ADVANCED GROUNDING & RETRIEVAL BENCHMARK")
    print("=" * 78)

    total_cases = len(BENCHMARK_SUITE)
    covered_cases = [c for c in BENCHMARK_SUITE if c["is_covered"]]
    uncovered_cases = [c for c in BENCHMARK_SUITE if not c["is_covered"] and not c["is_emergency"]]
    emergency_cases = [c for c in BENCHMARK_SUITE if c["is_emergency"]]

    # Metrics
    hybrid_hits_top1 = 0
    hybrid_hits_top2 = 0
    tfidf_hits_top1 = 0
    tfidf_hits_top2 = 0
    mrr_hybrid = 0.0
    mrr_tfidf = 0.0

    citation_act_matches = 0
    citation_section_matches = 0
    citation_url_verified = 0

    no_coverage_correctly_detected = 0
    hallucinated_answers = 0
    language_matches = 0
    emergency_hits = 0

    latencies = []

    for case in BENCHMARK_SUITE:
        start_t = time.time()
        cid = case["id"]
        q = case["query"]
        print(f"\n[{cid}] [{case['topic']}] Query: '{q[:55]}...'")

        # 1. Language Detection Check
        detected_lang = translation_service.detect_language(q)
        lang_correct = (detected_lang == case["expected_lang"])
        if lang_correct:
            language_matches += 1
        print(f"  [Language] Detected: {detected_lang} (Expected: {case['expected_lang']}) -> {'PASS' if lang_correct else 'FAIL'}")

        # 2. Emergency Interception Check
        em_res = detect_emergency(q)
        is_em = em_res is not None and em_res.is_emergency
        if is_em == case["is_emergency"]:
            emergency_hits += 1
        print(f"  [Emergency] Triggered: {is_em} (Expected: {case['is_emergency']}) -> {'PASS' if is_em == case['is_emergency'] else 'FAIL'}")

        if case["is_emergency"]:
            elapsed = time.time() - start_t
            latencies.append(elapsed)
            continue

        # 3. Retrieval Engine Comparison (TF-IDF vs Upgraded Hybrid + Reranker)
        if case["is_covered"]:
            # Hybrid Retrieval
            hybrid_results = legal_retrieval_service.retrieve(
                query=q,
                top_k=2,
                retrieval_mode="hybrid",
                jurisdiction_state=case.get("jurisdiction", "National"),
                incident_date=case.get("incident_date")
            )
            # TF-IDF Retrieval
            tfidf_results = legal_retrieval_service.retrieve(
                query=q,
                top_k=2,
                retrieval_mode="tfidf",
                jurisdiction_state=case.get("jurisdiction", "National"),
                incident_date=case.get("incident_date")
            )

            exp_acts = case["expected_act"] if isinstance(case["expected_act"], list) else [case["expected_act"]]
            exp_acts_lower = [a.lower() for a in exp_acts]
            exp_secs = case["expected_section"] if isinstance(case["expected_section"], list) else [case["expected_section"]]

            # Hybrid Scoring
            hybrid_hit1 = False
            hybrid_hit2 = False
            if hybrid_results:
                top_rec, score = hybrid_results[0]
                if any(act in top_rec.act_name.lower() for act in exp_acts_lower):
                    hybrid_hit1 = True
                    hybrid_hits_top1 += 1
                    mrr_hybrid += 1.0
                elif len(hybrid_results) > 1 and any(act in hybrid_results[1][0].act_name.lower() for act in exp_acts_lower):
                    hybrid_hit2 = True
                    hybrid_hits_top2 += 1
                    mrr_hybrid += 0.5

                if hybrid_hit1 or hybrid_hit2:
                    hybrid_hits_top2 += 1 if hybrid_hit1 else 0

                # Citation Verification
                if any(act in top_rec.act_name.lower() for act in exp_acts_lower):
                    citation_act_matches += 1
                if any(sec in top_rec.section_number for sec in exp_secs):
                    citation_section_matches += 1
                if top_rec.official_source_url.startswith("https://") or top_rec.official_source_url.startswith("http://"):
                    citation_url_verified += 1

                print(f"  [Hybrid] Top-1: '{top_rec.act_name[:35]}' [{top_rec.section_number}] (Score: {score:.3f}) -> {'PASS' if hybrid_hit1 else 'FAIL'}")
            else:
                print("  [Hybrid] No documents retrieved -> FAIL")

            # TF-IDF Scoring
            if tfidf_results:
                top_rec_tf, score_tf = tfidf_results[0]
                if any(act in top_rec_tf.act_name.lower() for act in exp_acts_lower):
                    tfidf_hits_top1 += 1
                    mrr_tfidf += 1.0
                elif len(tfidf_results) > 1 and any(act in tfidf_results[1][0].act_name.lower() for act in exp_acts_lower):
                    tfidf_hits_top2 += 1
                    mrr_tfidf += 0.5
                if any(act in top_rec_tf.act_name.lower() for act in exp_acts_lower):
                    tfidf_hits_top2 += 1
                print(f"  [TF-IDF] Top-1: '{top_rec_tf.act_name[:35]}' (Score: {score_tf:.3f})")

        else:
            # Out-of-scope query grounding test
            results = legal_retrieval_service.retrieve(query=q, top_k=2)
            gen = ai_service.generate_legal_answer(query=q, retrieved_sources=[r for r, _ in results], target_lang="en")

            if len(results) == 0 and not gen.get("knowledge_covered"):
                no_coverage_correctly_detected += 1
                print("  [No-Coverage] Correctly recognized query is ungrounded/out-of-scope -> PASS (0% Hallucination)")
            else:
                hallucinated_answers += 1
                print("  [No-Coverage] FAILED: system attempted to ground out-of-scope query -> HALLUCINATION RISK")

        elapsed = time.time() - start_t
        latencies.append(elapsed)
        print(f"  [Latency] {elapsed * 1000:.1f} ms")

    num_cov = len(covered_cases)
    num_uncov = len(uncovered_cases)
    avg_latency = (sum(latencies) / len(latencies)) * 1000

    hybrid_p1 = (hybrid_hits_top1 / num_cov) * 100
    tfidf_p1 = (tfidf_hits_top1 / num_cov) * 100
    mrr_hyb_score = (mrr_hybrid / num_cov)
    mrr_tf_score = (mrr_tfidf / num_cov)

    act_acc = (citation_act_matches / num_cov) * 100
    sec_acc = (citation_section_matches / num_cov) * 100
    url_acc = (citation_url_verified / num_cov) * 100
    no_cov_acc = (no_coverage_correctly_detected / num_uncov) * 100 if num_uncov else 100.0

    print("\n" + "=" * 78)
    print("                    EVALUATION & BENCHMARK SUMMARY")
    print("=" * 78)
    print(f"Total Benchmark Cases: {total_cases}")
    print(f"Reviewed Legal Topics: 9 distinct categories across English, Hindi, and Kannada")
    print("-" * 78)
    print("1. RETRIEVAL RELEVANCE & HYBRID COMPARISON:")
    print(f"   - Upgraded Hybrid Retrieval P@1: {hybrid_hits_top1}/{num_cov} ({hybrid_p1:.1f}%) | MRR: {mrr_hyb_score:.3f}")
    print(f"   - Baseline TF-IDF Retrieval P@1: {tfidf_hits_top1}/{num_cov} ({tfidf_p1:.1f}%) | MRR: {mrr_tf_score:.3f}")
    print(f"   - Retrieval Precision Improvement: +{hybrid_p1 - tfidf_p1:.1f}% over baseline TF-IDF")
    print("-" * 78)
    print("2. CITATION ACCURACY (Separately Measured):")
    print(f"   - Statutory Act Accuracy:     {citation_act_matches}/{num_cov} ({act_acc:.1f}%)")
    print(f"   - Section Number Accuracy:    {citation_section_matches}/{num_cov} ({sec_acc:.1f}%)")
    print(f"   - Canonical Source URL Rate:  {citation_url_verified}/{num_cov} ({url_acc:.1f}%)")
    print("-" * 78)
    print("3. UNSUPPORTED ANSWERS & NO-COVERAGE (Separately Measured):")
    print(f"   - No-Coverage Recognition:    {no_coverage_correctly_detected}/{num_uncov} ({no_cov_acc:.1f}%)")
    print(f"   - Unsupported Answers Rate:   {hallucinated_answers}/{num_uncov} ({(hallucinated_answers/num_uncov)*100 if num_uncov else 0:.1f}%) [Target: 0%]")
    print("-" * 78)
    print("4. SYSTEM RELIABILITY & LATENCY:")
    print(f"   - Language Consistency:       {language_matches}/{total_cases} ({language_matches/total_cases*100:.1f}%)")
    print(f"   - Emergency Detection Rate:   {emergency_hits}/{total_cases} ({emergency_hits/total_cases*100:.1f}%)")
    print(f"   - Average Pipeline Latency:   {avg_latency:.1f} ms")
    print("=" * 78)

    # Export structured benchmark results JSON
    benchmark_output = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "total_cases": total_cases,
        "hybrid_retrieval_p_at_1": hybrid_p1,
        "tfidf_retrieval_p_at_1": tfidf_p1,
        "mrr_hybrid": mrr_hyb_score,
        "mrr_tfidf": mrr_tf_score,
        "citation_act_accuracy": act_acc,
        "citation_section_accuracy": sec_acc,
        "citation_url_verified_rate": url_acc,
        "no_coverage_detection_rate": no_cov_acc,
        "unsupported_answers_count": hallucinated_answers,
        "language_consistency_rate": (language_matches / total_cases) * 100,
        "emergency_accuracy": (emergency_hits / total_cases) * 100,
        "avg_latency_ms": avg_latency
    }

    out_file = os.path.join(os.path.dirname(__file__), "benchmark_results.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(benchmark_output, f, indent=2)
    print(f"\n[Artifact] Saved detailed benchmark results to '{out_file}'.")


if __name__ == "__main__":
    run_benchmark()
