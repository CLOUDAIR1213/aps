from typing import List, Union

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.process import ProcessDef, ProcessRoute
from app.schemas.process import ProcessDefCreate, ProcessRouteCreate, ProcessRouteUpdate


async def create_process_def(db: AsyncSession, data: ProcessDefCreate) -> ProcessDef:
    proc = ProcessDef(name=data.name, description=data.description)
    db.add(proc)
    await db.commit()
    await db.refresh(proc)
    return proc


async def get_process_defs(db: AsyncSession) -> List[ProcessDef]:
    result = await db.execute(select(ProcessDef).order_by(ProcessDef.id))
    return list(result.scalars().all())


async def get_process_def(db: AsyncSession, proc_id: int) -> Union[ProcessDef, None]:
    result = await db.execute(select(ProcessDef).where(ProcessDef.id == proc_id))
    return result.scalar_one_or_none()


async def create_process_route(db: AsyncSession, data: ProcessRouteCreate) -> ProcessRoute:
    route = ProcessRoute(
        order_item_id=data.order_item_id,
        process_def_id=data.process_def_id,
        sequence=data.sequence,
        eligible_machines=data.eligible_machines,
        duration_per_unit=data.duration_per_unit,
        setup_time=data.setup_time,
    )
    db.add(route)
    await db.commit()
    await db.refresh(route)
    return route


async def get_routes_by_item(db: AsyncSession, item_id: int) -> List[ProcessRoute]:
    result = await db.execute(
        select(ProcessRoute).where(ProcessRoute.order_item_id == item_id).order_by(ProcessRoute.sequence)
    )
    return list(result.scalars().all())


async def update_process_route(
    db: AsyncSession, route_id: int, data: ProcessRouteUpdate
) -> Union[ProcessRoute, None]:
    result = await db.execute(select(ProcessRoute).where(ProcessRoute.id == route_id))
    route = result.scalar_one_or_none()
    if not route:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(route, field, value)
    await db.commit()
    await db.refresh(route)
    return route


async def delete_process_route(db: AsyncSession, route_id: int) -> bool:
    result = await db.execute(select(ProcessRoute).where(ProcessRoute.id == route_id))
    route = result.scalar_one_or_none()
    if not route:
        return False
    await db.delete(route)
    await db.commit()
    return True
