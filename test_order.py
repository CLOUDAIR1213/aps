import asyncio
import json
import sys
sys.path.append('/c/Users/48295/Desktop/aps/backend')

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

# Test create order
test_data = {
    "name": "测试订单",
    "customer": "测试客户",
    "priority": 1,
    "items": [
        {
            "name": "零件1",
            "quantity": 10,
            "deadline": "2024-12-31",
            "material": "钢材"
        }
    ]
}

response = client.post("/api/orders", json=test_data)
print(f"Status Code: {response.status_code}")
print(f"Response: {response.text}")