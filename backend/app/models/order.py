from datetime import datetime

from sqlalchemy import Column, DateTime, Enum, Integer, String, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    customer = Column(String(100), nullable=False)
    priority = Column(Integer, default=1)
    status = Column(String(20), default="draft")
    created_at = Column(DateTime, default=datetime.utcnow)

    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    name = Column(String(100), nullable=False)
    quantity = Column(Integer, default=1)
    deadline = Column(DateTime, nullable=True)
    material = Column(String(50), nullable=True)
    status = Column(String(20), default="draft")

    order = relationship("Order", back_populates="items")
    routes = relationship("ProcessRoute", back_populates="order_item", cascade="all, delete-orphan")
