from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class ScheduledOperation(Base):
    __tablename__ = "scheduled_operations"

    id = Column(Integer, primary_key=True, index=True)
    order_item_id = Column(Integer, ForeignKey("order_items.id"), nullable=False)
    process_def_id = Column(Integer, ForeignKey("process_defs.id"), nullable=False)
    machine_id = Column(Integer, ForeignKey("machines.id"), nullable=False)
    start_time = Column(Float, nullable=False)  # minutes from schedule origin
    end_time = Column(Float, nullable=False)
    sequence = Column(Integer, nullable=False)
    schedule_run_id = Column(String(36), nullable=False)

    order_item = relationship("OrderItem")
    process_def = relationship("ProcessDef")
    machine = relationship("Machine")
