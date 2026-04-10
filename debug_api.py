import asyncio
import logging
from app.database import async_session_factory
from app.models.order import Order, OrderItem
from app.schemas.order import OrderCreate
from datetime import datetime

# Setup logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

async def test_order_creation():
    try:
        async with async_session_factory() as session:
            # Test data
            data = OrderCreate(
                name="Debug Test",
                customer="Debug Customer",
                priority=1,
                items=[
                    {
                        "name": "Debug Item",
                        "quantity": 5,
                        "deadline": "2024-12-31",
                        "material": "Test Material"
                    }
                ]
            )

            logger.info(f"Creating order with data: {data}")

            # Create order
            order = Order(name=data.name, customer=data.customer, priority=data.priority)
            session.add(order)
            await session.flush()
            logger.info(f"Created order with ID: {order.id}")

            # Create item
            deadline = None
            if data.items[0].deadline:
                deadline = datetime.strptime(data.items[0].deadline, "%Y-%m-%d")
                logger.info(f"Parsed deadline: {deadline}")

            item = OrderItem(
                name=data.items[0].name,
                quantity=data.items[0].quantity,
                deadline=deadline,
                material=data.items[0].material,
                order_id=order.id
            )
            session.add(item)
            logger.info(f"Created item")

            # Commit
            await session.commit()
            logger.info("Committed successfully")

            return order

    except Exception as e:
        logger.error(f"Error: {e}")
        import traceback
        traceback.print_exc()
        raise

if __name__ == "__main__":
    asyncio.run(test_order_creation())