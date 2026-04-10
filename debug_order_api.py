import asyncio
import sys
import os
sys.path.append(os.getcwd())

from app.database import async_session_factory
from app.models.order import Order, OrderItem
from sqlalchemy import select

async def test_orders():
    """Test order operations"""
    try:
        async with async_session_factory() as session:
            # Test 1: Simple select
            print("Test 1: Simple SELECT...")
            result = await session.execute(select(Order).limit(1))
            orders = result.scalars().all()
            print(f"Found {len(orders)} orders")
            if orders:
                print(f"First order: ID={orders[0].id}, Name={orders[0].name}")

            # Test 2: Get by ID
            print("\nTest 2: SELECT by ID...")
            result = await session.execute(select(Order).where(Order.id == 1))
            order = result.scalar_one_or_none()
            if order:
                print(f"Order 1: Name={order.name}, Customer={order.customer}")
                print(f"Items count: {len(order.items)}")

            # Test 3: Create new order
            print("\nTest 3: CREATE new order...")
            new_order = Order(name="Debug Test", customer="Debug", priority=1)
            session.add(new_order)
            await session.flush()
            print(f"Created order with ID: {new_order.id}")

            # Test 4: Create item
            new_item = OrderItem(
                name="Debug Item",
                quantity=5,
                order_id=new_order.id
            )
            session.add(new_item)
            print(f"Created item")

            # Test 5: Commit
            print("\nTest 5: COMMIT...")
            await session.commit()
            print(f"Success! Order ID: {new_order.id}")

    except Exception as e:
        print(f"\nERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_orders())