import urllib.request
import json

def test():
    req = urllib.request.urlopen('http://127.0.0.1:8000/api/lawyers')
    data = json.loads(req.read().decode('utf-8'))
    print(f"Total Lawyers in Directory: {data['total']}")
    print(f"Available Languages: {data.get('available_languages')}")
    print()

    target_languages = ['Gujarati', 'Malayalam', 'Punjabi', 'Odia']
    for lang in target_languages:
        url = f'http://127.0.0.1:8000/api/lawyers?language={lang}'
        res = urllib.request.urlopen(url)
        d = json.loads(res.read().decode('utf-8'))
        print(f"=== Language: {lang} ({d['total']} Advocates Found) ===")
        for adv in d['lawyers']:
            print(f" • [{adv['id']}] {adv['name']} | {adv['city']}, {adv['state']} | {adv['court_of_practice']}")
            print(f"   Bar ID: {adv['bar_council_id']} | Fee: {adv['consultation_fee']} | Legal Aid: {adv['is_legal_aid']}")
            print(f"   Languages: {', '.join(adv['languages'])}")
            print(f"   Specializations: {', '.join(adv['specializations'])}")
        print()

if __name__ == '__main__':
    test()
