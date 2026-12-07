import urllib.request
import json

try:
    print("Testing /api/business...")
    res = urllib.request.urlopen("http://127.0.0.1:8000/api/business?limit=5")
    data = json.loads(res.read().decode('utf-8'))
    print(f"Success! Total matched: {data.get('total')}")
    print("First opportunity type counts:")
    for tc in data.get('type_counts', [])[:3]:
        print(tc)
    print("Feasibility counts:")
    for fc in data.get('feasibility_counts', []):
        print(fc)

    # Let's check first result id
    if data.get('results'):
        first_id = data['results'][0]['id']
        print(f"\nTesting /api/business/{first_id}...")
        res_detail = urllib.request.urlopen(f"http://127.0.0.1:8000/api/business/{first_id}")
        data_detail = json.loads(res_detail.read().decode('utf-8'))
        print(f"Success! Idea: {data_detail.get('idea')[:100]}...")
        print(f"Paper Title: {data_detail.get('paper_title')[:100]}...")
        print(f"Related Paper Opps Count: {len(data_detail.get('related_paper_opps', []))}")
        print(f"Related Topic Opps Count: {len(data_detail.get('related_topic_opps', []))}")
except Exception as e:
    print(f"Error testing endpoints: {e}")
