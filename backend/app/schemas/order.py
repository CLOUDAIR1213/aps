from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class OrderItemCreate(BaseModel):
    name: str
    quantity: int = 1
    deadline: Optional[str] = None
    material: Optional[str] = None


class OrderItemUpdate(BaseModel):
    name: Optional[str] = None
    quantity: Optional[int] = None
    deadline: Optional[str] = None
    material: Optional[str] = None
    status: Optional[str] = None


class OrderItemResponse(BaseModel):
    id: int
    order_id: int
    name: str
    quantity: int
    deadline: Optional[datetime]
    material: Optional[str]
    status: str

    class Config:
        from_attributes = True
        arbitrary_types_allowed = True


class OrderCreate(BaseModel):
    name: str
    customer: str
    priority: int = 1
    items: List[OrderItemCreate] = []


class OrderUpdate(BaseModel):
    name: Optional[str] = None
    customer: Optional[str] = None
    priority: Optional[int] = None
    status: Optional[str] = None


class OrderResponse(BaseModel):
    id: int
    name: str
    customer: str
    priority: int
    status: str
    created_at: datetime
    items: List[OrderItemResponse] = []

    class Config:
        from_attributes = True
        arbitrary_types_allowed = True
