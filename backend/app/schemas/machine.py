from typing import Optional

from pydantic import BaseModel


class MachineCreate(BaseModel):
    name: str
    machine_type: str
    status: str = "active"


class MachineUpdate(BaseModel):
    name: Optional[str] = None
    machine_type: Optional[str] = None
    status: Optional[str] = None


class MachineResponse(BaseModel):
    id: int
    name: str
    machine_type: str
    status: str

    class Config:
        from_attributes = True
