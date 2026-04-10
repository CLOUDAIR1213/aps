from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "sqlite:///./aps.db"
engine = create_engine(DATABASE_URL, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

with SessionLocal() as db:
    # Get all orders
    result = db.execute(text("SELECT * FROM orders LIMIT 5"))
    orders = result.fetchall()

    print("Orders in database:")
    for order in orders:
        print(f"ID: {order.id}, Name: {order.name}, Customer: {order.customer}")

    # Check order_items
    result_items = db.execute(text("SELECT * FROM order_items LIMIT 5"))
    items = result_items.fetchall()

    print("\nOrder items:")
    for item in items:
        print(f"ID: {item.id}, Order ID: {item.order_id}, Name: {item.name}, Deadline: {item.deadline}")