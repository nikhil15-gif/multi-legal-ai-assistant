import urllib.request
import json
import time

base = 'http://127.0.0.1:8000/api/chat'
for prov in ['gemini', 'dual']:
    t0 = time.time()
    payload = json.dumps({
        'query': 'Can I get a refund for a defective phone under Consumer Protection Act?',
        'language': 'en',
        'ai_provider': prov
    }).encode('utf-8')
    req = urllib.request.Request(base, data=payload, headers={'Content-Type': 'application/json'}, method='POST')
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode('utf-8'))
        dur = round(time.time() - t0, 2)
        print(f"Provider [{prov}]: {dur}s | provider_used={data.get('ai_provider')} | model={data.get('model_used')}")
        print("Answer preview:", data['answer'][:120])
        print("Claim Citations:", len(data.get('claim_citations', [])))
        print("-" * 50)
