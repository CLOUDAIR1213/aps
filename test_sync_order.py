from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from datetime import datetime

DATABASE_URL = "sqlite:///./aps.db"
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_order_sync(name, customer, priority=1):
    try:
        with SessionLocal() as db:
            # Insert order
            result = db.execute(text("""
                INSERT INTO orders (name, customer, priority, status, created_at)
                VALUES (:name, :customer, :priority, 'draft', :created_at)
            """), {
                'name': name,
                'customer': customer,
                'priority': priority,
                'created_at': datetime.utcnow()
            })

            order_id = result.lastrowid

            # Insert item
            db.execute(text("""
                INSERT INTO order_items (order_id, name, quantity, deadline, material, status)
                VALUES (:order_id, :name, :quantity, :deadline, :material, 'draft')
            """), {
                'order_id': order_id,
                'name': '测试零件',
                'quantity': 10,
                'deadline': None,
                'material': '钢材'
            })

            db.commit()
            print(f"Created order {order_id}")
            return order_id

    except Exception as e:
        print(f"Error: {e}")
        return None

# Test
create_order_sync("测试订单3", "测试客户3")