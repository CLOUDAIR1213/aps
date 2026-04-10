"""Scheduler DTOs - pure Python, no framework dependencies."""

from dataclasses import dataclass
from typing import List


@dataclass
class MachineInfo:
    id: int
    name: str


@dataclass
class OperationDef:
    """Definition of one operation within a job."""
    job_id: int
    job_name: str
    operation_id: int
    process_name: str
    sequence: int
    eligible_machines: List[int]
    duration: float  # total minutes (setup + per_unit * quantity)


@dataclass
class ScheduledOp:
    """Result of scheduling one operation."""
    job_id: int
    job_name: str
    operation_id: int
    process_name: str
    sequence: int
    machine_id: int
    machine_name: str
    start: float
    end: float


@dataclass
class SchedulingProblem:
    """Input to the scheduler engine."""
    machines: List[MachineInfo]
    jobs: List[OperationDef]  # flat list of all operations across all order items


@dataclass
class SchedulingResult:
    """Output from the scheduler engine."""
    schedule_run_id: str
    makespan: float
    operations: List[ScheduledOp]
