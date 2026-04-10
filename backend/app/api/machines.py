from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.machine import MachineCreate, MachineResponse, MachineUpdate
from app.services import machine_service

router = APIRouter(prefix="/api/machines", tags=["machines"])


@router.get("", response_model=list[MachineResponse])
async def list_machines(db: AsyncSession = Depends(get_db)):
    return await machine_service.get_machines(db)


@router.get("/{machine_id}", response_model=MachineResponse)
async def get_machine(machine_id: int, db: AsyncSession = Depends(get_db)):
    machine = await machine_service.get_machine(db, machine_id)
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")
    return machine


@router.post("", response_model=MachineResponse, status_code=201)
async def create_machine(data: MachineCreate, db: AsyncSession = Depends(get_db)):
    return await machine_service.create_machine(db, data)


@router.put("/{machine_id}", response_model=MachineResponse)
async def update_machine(
    machine_id: int, data: MachineUpdate, db: AsyncSession = Depends(get_db)
):
    machine = await machine_service.update_machine(db, machine_id, data)
    if not machine:
        raise HTTPException(status_code=404, detail="Machine not found")
    return machine


@router.delete("/{machine_id}", status_code=204)
async def delete_machine(machine_id: int, db: AsyncSession = Depends(get_db)):
    success = await machine_service.delete_machine(db, machine_id)
    if not success:
        raise HTTPException(status_code=404, detail="Machine not found")
