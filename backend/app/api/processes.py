from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.process import (
    ProcessDefCreate,
    ProcessDefResponse,
    ProcessRouteCreate,
    ProcessRouteResponse,
    ProcessRouteUpdate,
)
from app.services import process_service

router = APIRouter(prefix="/api", tags=["processes"])


@router.get("/process-defs", response_model=list[ProcessDefResponse])
async def list_process_defs(db: AsyncSession = Depends(get_db)):
    return await process_service.get_process_defs(db)


@router.get("/process-defs/{proc_id}", response_model=ProcessDefResponse)
async def get_process_def(proc_id: int, db: AsyncSession = Depends(get_db)):
    proc = await process_service.get_process_def(db, proc_id)
    if not proc:
        raise HTTPException(status_code=404, detail="Process definition not found")
    return proc


@router.post("/process-defs", response_model=ProcessDefResponse, status_code=201)
async def create_process_def(data: ProcessDefCreate, db: AsyncSession = Depends(get_db)):
    return await process_service.create_process_def(db, data)


@router.post("/process-routes", response_model=ProcessRouteResponse, status_code=201)
async def create_process_route(
    data: ProcessRouteCreate, db: AsyncSession = Depends(get_db)
):
    return await process_service.create_process_route(db, data)


@router.put("/process-routes/{route_id}", response_model=ProcessRouteResponse)
async def update_process_route(
    route_id: int, data: ProcessRouteUpdate, db: AsyncSession = Depends(get_db)
):
    route = await process_service.update_process_route(db, route_id, data)
    if not route:
        raise HTTPException(status_code=404, detail="Process route not found")
    return route


@router.delete("/process-routes/{route_id}", status_code=204)
async def delete_process_route(route_id: int, db: AsyncSession = Depends(get_db)):
    success = await process_service.delete_process_route(db, route_id)
    if not success:
        raise HTTPException(status_code=404, detail="Process route not found")
