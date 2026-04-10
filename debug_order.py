import requests
import json

# Test different request formats
test_cases = [
    {
        "name": "Simple test",
        "data": {"name": "test", "customer": "test"},
        "expected": "success"
    },
    {
        "name": "With items",
        "data": {
            "name": "test",
            "customer": "test",
            "items": [{"name": "item1", "quantity": 10}]
        },
        "expected": "success"
    },
    {
        "name": "With Chinese",
        "data": {"name": "测试", "customer": "测试"},
        "expected": "success"
    }
]

url = "http://localhost:8000/api/orders"

for case in test_cases:
    print(f"\n=== {case['name']} ===")
    print(f"Data: {json.dumps(case['data'], ensure_ascii=False)}")

    try:
        response = requests.post(
            url,
            json=case['data'],
            headers={'Content-Type': 'application/json'}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.text}")

        if response.status_code == 201:
            print("SUCCESS!")
        else:
            print("FAILED")

    except Exception as e:
        print(f"ERROR: {str(e)}")