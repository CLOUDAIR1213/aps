from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.schemas.order import (
    OrderCreate,
    OrderResponse,
    OrderUpdate,
    OrderItemCreate,
    OrderItemResponse,
    OrderItemUpdate,
)
from app.services import order_service

router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.get("", response_model=List[OrderResponse])
async def list_orders(db: AsyncSession = Depends(get_db)):
    return await order_service.get_orders(db)


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(order_id: int, db: AsyncSession = Depends(get_db)):
    order = await order_service.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.post("", response_model=OrderResponse, status_code=201)
async def create_order(data: OrderCreate, db: AsyncSession = Depends(get_db)):
    return await order_service.create_order(db, data)


@router.put("/{order_id}", response_model=OrderResponse)
async def update_order(order_id: int, data: OrderUpdate, db: AsyncSession = Depends(get_db)):
    order = await order_service.update_order(db, order_id, data)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.delete("/{order_id}", status_code=204)
async def delete_order(order_id: int, db: AsyncSession = Depends(get_db)):
    success = await order_service.delete_order(db, order_id)
    if not success:
        raise HTTPException(status_code=404, detail="Order not found")


@router.post("/{order_id}/items", response_model=OrderItemResponse, status_code=201)
async def add_order_item(
    order_id: int, data: OrderItemCreate, db: AsyncSession = Depends(get_db)
):
    order = await order_service.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return await order_service.create_order_item(db, order_id, data)


@router.put("/items/{item_id}", response_model=OrderItemResponse)
async def update_order_item(
    item_id: int, data: OrderItemUpdate, db: AsyncSession = Depends(get_db)
):
    item = await order_service.update_order_item(db, item_id, data)
    if not item:
        raise HTTPException(status_code=404, detail="Order item not found")
    return item


@router.delete("/items/{item_id}", status_code=204)
async def delete_order_item(item_id: int, db: AsyncSession = Depends(get_db)):
    success = await order_service.delete_order_item(db, item_id)
    if not success:
        raise HTTPException(status_code=404, detail="Order item not found")
