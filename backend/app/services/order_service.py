from datetime import datetime
from typing import List, Union

from sqlalchemy import select
from sqlalchemy.orm import joinedload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.order import Order, OrderItem
from app.schemas.order import OrderCreate, OrderUpdate, OrderItemCreate


def parse_deadline(deadline_value):
    if not deadline_value:
        return None

    if isinstance(deadline_value, datetime):
        return deadline_value

    try:
        return datetime.strptime(deadline_value, "%Y-%m-%d")
    except ValueError:
        return None


async def create_order(db: AsyncSession, data: OrderCreate) -> Order:
    try:
        order = Order(name=data.name, customer=data.customer, priority=data.priority)
        db.add(order)
        await db.flush()

        for item_data in data.items:
            item = OrderItem(
                name=item_data.name,
                quantity=item_data.quantity,
                deadline=parse_deadline(item_data.deadline),
                material=item_data.material,
                order_id=order.id,
            )
            db.add(item)

        await db.commit()
        return await get_order(db, order.id)
    except Exception as e:
        print(f"Error in create_order: {e}")
        raise


async def get_orders(db: AsyncSession) -> List[Order]:
    result = await db.execute(
        select(Order)
        .options(joinedload(Order.items))
        .order_by(Order.created_at.desc())
    )
    return list(result.unique().scalars().all())


async def get_order(db: AsyncSession, order_id: int) -> Union[Order, None]:
    result = await db.execute(
        select(Order)
        .options(joinedload(Order.items))
        .where(Order.id == order_id)
    )
    return result.unique().scalar_one_or_none()


async def update_order(db: AsyncSession, order_id: int, data: OrderUpdate) -> Union[Order, None]:
    order = await get_order(db, order_id)
    if not order:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(order, field, value)
    await db.commit()
    return await get_order(db, order_id)


async def delete_order(db: AsyncSession, order_id: int) -> bool:
    order = await get_order(db, order_id)
    if not order:
        return False
    await db.delete(order)
    await db.commit()
    return True


async def create_order_item(db: AsyncSession, order_id: int, data: OrderItemCreate) -> OrderItem:
    item = OrderItem(
        order_id=order_id,
        name=data.name,
        quantity=data.quantity,
        deadline=parse_deadline(data.deadline),
        material=data.material,
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


async def update_order_item(db: AsyncSession, item_id: int, data) -> Union[OrderItem, None]:
    result = await db.execute(select(OrderItem).where(OrderItem.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        if field == "deadline":
            value = parse_deadline(value)
        setattr(item, field, value)
    await db.commit()
    await db.refresh(item)
    return item


async def delete_order_item(db: AsyncSession, item_id: int) -> bool:
    result = await db.execute(select(OrderItem).where(OrderItem.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        return False
    await db.delete(item)
    await db.commit()
    return True
