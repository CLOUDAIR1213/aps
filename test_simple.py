# Simple test without date field
import json

data = {
    "name": "测试订单",
    "customer": "测试客户",
    "priority": 1,
    "items": [
        {
            "name": "零件1",
            "quantity": 10,
            "material": "钢材"
        }
    ]
}

print(json.dumps(data, ensure_ascii=False))