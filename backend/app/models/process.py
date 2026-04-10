from sqlalchemy import Column, Float, ForeignKey, Integer, String, JSON
from sqlalchemy.orm import relationship

from app.database import Base


class ProcessDef(Base):
    __tablename__ = "process_defs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(String(200), nullable=True)

    routes = relationship("ProcessRoute", back_populates="process_def")


class ProcessRoute(Base):
    __tablename__ = "process_routes"

    id = Column(Integer, primary_key=True, index=True)
    order_item_id = Column(Integer, ForeignKey("order_items.id"), nullable=False)
    process_def_id = Column(Integer, ForeignKey("process_defs.id"), nullable=False)
    sequence = Column(Integer, nullable=False)
    eligible_machines = Column(JSON, nullable=False)  # list of machine IDs
    duration_per_unit = Column(Float, nullable=False)  # minutes per unit
    setup_time = Column(Float, default=0.0)  # minutes

    order_item = relationship("OrderItem", back_populates="routes")
    process_def = relationship("ProcessDef", back_populates="routes")
