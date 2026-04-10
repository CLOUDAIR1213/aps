"""Scheduling Service - bridges database models with the independent Scheduler Engine."""

import uuid
from typing import List, Dict

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.machine import Machine
from app.models.order import OrderItem
from app.models.process import ProcessDef, ProcessRoute
from app.models.schedule import ScheduledOperation
from app.scheduler.engine import SchedulerEngine
from app.scheduler.models import (
    MachineInfo,
    OperationDef,
    SchedulingProblem,
    SchedulingResult,
)


async def build_problem_from_db(db: AsyncSession) -> SchedulingProblem:
    """Convert all pending order items and their routes into a SchedulingProblem."""
    # Get active machines
    machine_result = await db.execute(
        select(Machine).where(Machine.status == "active").order_by(Machine.id)
    )
    machines = [
        MachineInfo(id=m.id, name=m.name) for m in machine_result.scalars().all()
    ]

    # Get all order items with status 'draft' or 'confirmed' (not completed)
    item_result = await db.execute(
        select(OrderItem)
        .where(OrderItem.status.in_(["draft", "confirmed", "scheduled"]))
        .order_by(OrderItem.id)
    )
    items = item_result.scalars().all()

    # Get process defs for name lookup
    proc_result = await db.execute(select(ProcessDef))
    proc_map = {p.id: p.name for p in proc_result.scalars().all()}

    jobs = []
    for item in items:
        # Get routes for this item
        route_result = await db.execute(
            select(ProcessRoute)
            .where(ProcessRoute.order_item_id == item.id)
            .order_by(ProcessRoute.sequence)
        )
        routes = route_result.scalars().all()

        for route in routes:
            duration = route.setup_time + route.duration_per_unit * item.quantity
            jobs.append(
                OperationDef(
                    job_id=item.id,
                    job_name=item.name,
                    operation_id=route.id,
                    process_name=proc_map.get(route.process_def_id, ""),
                    sequence=route.sequence,
                    eligible_machines=route.eligible_machines,
                    duration=duration,
                )
            )

    return SchedulingProblem(machines=machines, jobs=jobs)


async def run_schedule(db: AsyncSession, timeout_seconds: int = 30) -> dict:
    """Run full scheduling optimization and persist results.

    Returns dict with status, makespan, and operation count.
    """
    problem = await build_problem_from_db(db)

    if not problem.jobs:
        return {"status": "no_data", "message": "No schedulable items found"}

    engine = SchedulerEngine(timeout_seconds=timeout_seconds)
    result = engine.solve(problem)

    if result is None:
        return {"status": "infeasible", "message": "No feasible schedule found"}

    # Clear previous schedule
    schedule_run_id = result.schedule_run_id

    # Save scheduled operations
    for sop in result.operations:
        scheduled_op = ScheduledOperation(
            order_item_id=sop.job_id,
            process_def_id=sop.operation_id,  # route id maps to process_def via route
            machine_id=sop.machine_id,
            start_time=sop.start,
            end_time=sop.end,
            sequence=sop.sequence,
            schedule_run_id=schedule_run_id,
        )
        db.add(scheduled_op)

    # Update item statuses
    job_ids = set(sop.job_id for sop in result.operations)
    for item_id in job_ids:
        stmt = select(OrderItem).where(OrderItem.id == item_id)
        item_result = await db.execute(stmt)
        item = item_result.scalar_one_or_none()
        if item:
            item.status = "scheduled"

    await db.commit()

    return {
        "status": "success",
        "schedule_run_id": schedule_run_id,
        "makespan": result.makespan,
        "operation_count": len(result.operations),
    }


async def get_latest_schedule(db: AsyncSession) -> List[Dict]:
    """Get the latest schedule with enriched data."""
    result = await db.execute(
        select(ScheduledOperation)
        .order_by(ScheduledOperation.schedule_run_id.desc())
        .limit(500)
    )
    ops = result.scalars().all()

    if not ops:
        return []

    # Get the latest schedule_run_id
    latest_run_id = ops[0].schedule_run_id

    # Filter to latest run and enrich
    enriched = []
    for op in ops:
        if op.schedule_run_id != latest_run_id:
            continue

        # Get item name
        item_result = await db.execute(
            select(OrderItem).where(OrderItem.id == op.order_item_id)
        )
        item = item_result.scalar_one_or_none()

        # Get process name
        proc_result = await db.execute(
            select(ProcessDef).where(ProcessDef.id == op.process_def_id)
        )
        proc = proc_result.scalar_one_or_none()

        # Get machine name
        machine_result = await db.execute(
            select(Machine).where(Machine.id == op.machine_id)
        )
        machine = machine_result.scalar_one_or_none()

        customer = ""
        if item:
            cust_result = await db.execute(select(OrderItem).where(OrderItem.id == item.id))
            item2 = cust_result.scalar_one_or_none()
            if item2 and item2.order:
                customer = item2.order.customer

        enriched.append({
            "id": op.id,
            "order_item_id": op.order_item_id,
            "order_item_name": item.name if item else "",
            "process_def_id": op.process_def_id,
            "process_name": proc.name if proc else "",
            "machine_id": op.machine_id,
            "machine_name": machine.name if machine else "",
            "start_time": op.start_time,
            "end_time": op.end_time,
            "sequence": op.sequence,
            "schedule_run_id": op.schedule_run_id,
            "customer": customer,
        })

    return enriched
