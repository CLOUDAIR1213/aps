from typing import List, Union

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.machine import Machine
from app.schemas.machine import MachineCreate, MachineUpdate


async def create_machine(db: AsyncSession, data: MachineCreate) -> Machine:
    machine = Machine(name=data.name, machine_type=data.machine_type, status=data.status)
    db.add(machine)
    await db.commit()
    await db.refresh(machine)
    return machine


async def get_machines(db: AsyncSession) -> List[Machine]:
    result = await db.execute(select(Machine).order_by(Machine.id))
    return list(result.scalars().all())


async def get_machine(db: AsyncSession, machine_id: int) -> Union[Machine, None]:
    result = await db.execute(select(Machine).where(Machine.id == machine_id))
    return result.scalar_one_or_none()


async def update_machine(db: AsyncSession, machine_id: int, data: MachineUpdate) -> Union[Machine, None]:
    machine = await get_machine(db, machine_id)
    if not machine:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(machine, field, value)
    await db.commit()
    await db.refresh(machine)
    return machine


async def delete_machine(db: AsyncSession, machine_id: int) -> bool:
    machine = await get_machine(db, machine_id)
    if not machine:
        return False
    await db.delete(machine)
    await db.commit()
    return True
