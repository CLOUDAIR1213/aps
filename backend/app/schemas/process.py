from typing import Optional

from pydantic import BaseModel


class ProcessDefCreate(BaseModel):
    name: str
    description: Optional[str] = None


class ProcessDefResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]

    class Config:
        from_attributes = True


class ProcessRouteCreate(BaseModel):
    order_item_id: int
    process_def_id: int
    sequence: int
    eligible_machines: list[int]
    duration_per_unit: float
    setup_time: float = 0.0


class ProcessRouteUpdate(BaseModel):
    process_def_id: Optional[int] = None
    sequence: Optional[int] = None
    eligible_machines: Optional[list[int]] = None
    duration_per_unit: Optional[float] = None
    setup_time: Optional[float] = None


class ProcessRouteResponse(BaseModel):
    id: int
    order_item_id: int
    process_def_id: int
    sequence: int
    eligible_machines: list[int]
    duration_per_unit: float
    setup_time: float

    class Config:
        from_attributes = True
