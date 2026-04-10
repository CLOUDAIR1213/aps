from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.services import scheduling_service

router = APIRouter(prefix="/api/schedule", tags=["scheduling"])


@router.post("/run")
async def run_scheduling(
    timeout: int = Query(30, ge=5, le=300),
    db: AsyncSession = Depends(get_db),
):
    """Run the CP-SAT scheduling optimizer on all pending orders.

    Clears any existing schedule and computes a new optimal schedule
    that minimizes overall makespan.
    """
    result = await scheduling_service.run_schedule(db, timeout_seconds=timeout)
    return result


@router.get("/result")
async def get_schedule_result(db: AsyncSession = Depends(get_db)):
    """Get the latest computed schedule."""
    ops = await scheduling_service.get_latest_schedule(db)
    return {"operations": ops}
