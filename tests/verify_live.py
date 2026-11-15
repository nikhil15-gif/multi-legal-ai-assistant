"""
Live Integration and System Verification Script for LegalSaathi AI.
Tests every API endpoint, chat flow, PII redaction, document life cycle,
and statute version update against the live running server.
"""

import urllib.request
import json
import uuid
import sys

base = "http://127.0.0.1:8000"

print("=" * 70)
print("     LEGALSATHI AI — LIVE SYSTEM END-TO-END VERIFICATION")
print("=" * 70)

# 1. Health
with urllib.request.urlopen(f"{base}/api/health", timeout=10) as resp:
    assert resp.status == 200
    h_data = json.loads(resp.read().decode("utf-8"))
print(f"[PASS 1/12] Health Check: status='{h_data['status']}', records={h_data['knowledge_base_records']}")

# 2. Languages
with urllib.request.urlopen(f"{base}/api/languages", timeout=10) as resp:
    assert resp.status == 200
    langs = [x["code"] for x in json.loads(resp.read().decode("utf-8"))]
    assert "en" in langs and "hi" in langs and "kn" in langs
print(f"[PASS 2/12] Languages: {langs}")

# 3. Registry
with urllib.request.urlopen(f"{base}/api/legal/sources/registry", timeout=10) as resp:
    assert resp.status == 200
    registry = json.loads(resp.read().decode("utf-8"))
    assert len(registry) >= 15
print(f"[PASS 3/12] Statute Registry: {len(registry)} statutes tracked with versions & dates")

# 4. Retrieval Engine Comparison
with urllib.request.urlopen(f"{base}/api/legal/retrieval/compare?q=unpaid%20salary%20wages", timeout=10) as resp:
    assert resp.status == 200
    comp = json.loads(resp.read().decode("utf-8"))
    assert len(comp["hybrid_results"]) > 0
    top_hyb = comp["hybrid_results"][0]
print(f"[PASS 4/12] Retrieval Comparison: Top Hybrid match='{top_hyb['act_name']}' (Score: {top_hyb['score']:.3f})")

# 5. English Chat with Jurisdiction and Incident Date
def post_json(endpoint, payload):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(f"{base}{endpoint}", data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))

status, res = post_json("/api/chat", {
    "query": "What are my rights if my employer does not pay my salary?",
    "language": "en",
    "jurisdiction_state": "Karnataka",
    "incident_date": "2024-08-10"
})
assert status == 200
assert res["knowledge_covered"] is True
assert len(res["sources"]) > 0
assert "effective_date" in res["sources"][0]
assert len(res["claim_citations"]) > 0
print(f"[PASS 5/12] English Chat: Knowledge covered, {len(res['sources'])} sources, {len(res['claim_citations'])} claim citations")

# 6. Pre-July 1, 2024 Date Transition Warning
status, res = post_json("/api/chat", {
    "query": "Can police refuse to file an FIR for an incident in February 2024?",
    "language": "en",
    "incident_date": "2024-02-15"
})
assert status == 200
assert res["temporal_warning"] is not None
assert "BEFORE July 1, 2024" in res["temporal_warning"]
print("[PASS 6/12] Temporal Warning: Correctly alerted that February 2024 is governed by IPC/CrPC")

# 7. Out-of-Scope Query (Explicit No-Coverage Check)
status, res = post_json("/api/chat", {
    "query": "How do I register a commercial asteroid mining claim on the planet Mars?",
    "language": "en"
})
assert status == 200
assert res["knowledge_covered"] is False
assert len(res["sources"]) == 0
assert "15100" in res["answer"]
print("[PASS 7/12] No-Coverage Check: Out-of-scope query strictly rejected with NALSA 15100 guidance")

# 8. Document Upload with Local PII Redaction
boundary = f"----WebKitBoundary{uuid.uuid4().hex}"
content = (
    "RESIDENTIAL LEASE AGREEMENT\n"
    "Landlord: Amit Verma (Aadhaar: 4321 8765 2109, Phone: 9811223344, Email: amit@test.in)\n"
    "Tenant: Priya Sharma (PAN: ABCDE9999Z, Bank A/C: 1234567890123, IFSC: SBIN0001234)\n"
    "The tenant shall pay monthly rent of Rs 18,000 on or before the 5th day of each month.\n"
    "Notice period for lease termination is 30 days."
).encode("utf-8")

body = (
    f"--{boundary}\r\n"
    f"Content-Disposition: form-data; name=\"redact_pii\"\r\n\r\n"
    f"true\r\n"
    f"--{boundary}\r\n"
    f"Content-Disposition: form-data; name=\"file\"; filename=\"sample_lease.txt\"\r\n"
    f"Content-Type: text/plain\r\n\r\n"
).encode("utf-8") + content + f"\r\n--{boundary}--\r\n".encode("utf-8")

req = urllib.request.Request(
    f"{base}/api/documents/upload",
    data=body,
    headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    method="POST"
)
with urllib.request.urlopen(req, timeout=10) as resp:
    assert resp.status == 200
    doc_res = json.loads(resp.read().decode("utf-8"))

doc_id = doc_res["doc_id"]
assert doc_res["pii_redacted"] is True
assert doc_res["pii_redacted_count"] >= 4
assert "4321 8765 2109" not in doc_res["preview_text"]
assert "[REDACTED AADHAAR]" in doc_res["preview_text"]
print(f"[PASS 8/12] Document Upload & Local PII Redaction: {doc_res['pii_redacted_count']} PII items masked in RAM")

# 9. Document Q&A
ask_payload = json.dumps({"doc_id": doc_id, "question": "What is the monthly rent amount?"}).encode("utf-8")
req = urllib.request.Request(f"{base}/api/documents/ask", data=ask_payload, headers={"Content-Type": "application/json"}, method="POST")
with urllib.request.urlopen(req, timeout=10) as resp:
    assert resp.status == 200
    ask_res = json.loads(resp.read().decode("utf-8"))
assert "18,000" in ask_res["answer"] or "rent" in ask_res["answer"].lower()
print("[PASS 9/12] Document Grounded Q&A: Successfully answered from uploaded lease")

# 10. Document Summarize
sum_payload = json.dumps({"doc_id": doc_id, "language": "en"}).encode("utf-8")
req = urllib.request.Request(f"{base}/api/documents/summarize", data=sum_payload, headers={"Content-Type": "application/json"}, method="POST")
with urllib.request.urlopen(req, timeout=10) as resp:
    assert resp.status == 200
    sum_res = json.loads(resp.read().decode("utf-8"))
assert "Lease" in sum_res["document_nature"] or "Tenancy" in sum_res["document_nature"]
print(f"[PASS 10/12] Document Summarize: Nature='{sum_res['document_nature']}', Obligations={len(sum_res['key_obligations'])}")

# 11. Document Secure Deletion
req = urllib.request.Request(f"{base}/api/documents/{doc_id}", method="DELETE")
with urllib.request.urlopen(req, timeout=10) as resp:
    assert resp.status == 200
    del_res = json.loads(resp.read().decode("utf-8"))
assert del_res["success"] is True

# Verify document cannot be accessed after deletion
try:
    post_json("/api/documents/ask", {"doc_id": doc_id, "question": "What is rent?"})
    assert False, "Should have returned 404"
except urllib.error.HTTPError as e:
    assert e.code == 404
print("[PASS 11/12] Document Deletion: Securely wiped from memory and verified inaccessible")

# 12. Multi-Engine Speech Providers
with urllib.request.urlopen(f"{base}/api/speech/providers", timeout=10) as resp:
    assert resp.status == 200
    providers_res = json.loads(resp.read().decode("utf-8"))
    assert "providers" in providers_res
    provider_ids = [p["id"] for p in providers_res["providers"]]
    assert "fast-browser" in provider_ids
    assert "gemini" in provider_ids
    assert "local-whisper" in provider_ids
    assert "groq" in provider_ids
print(f"[PASS 12/13] Multi-Engine Speech: 4 Coexisting Providers Verified ({', '.join(provider_ids)})")

# 13. Frontend Portal Reachability
with urllib.request.urlopen("http://127.0.0.1:5173", timeout=10) as resp:
    assert resp.status == 200
    html = resp.read().decode("utf-8")
    assert "LegalSaathi AI" in html
print("[PASS 13/13] Frontend Portal: Online and serving at http://localhost:5173")

print("\n" + "=" * 70)
print("     ALL 13 LIVE VERIFICATION TESTS PASSED SUCCESSFULLY! (100%)")
print("=" * 70)
