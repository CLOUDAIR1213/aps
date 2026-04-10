"""OR-Tools CP-SAT Job Shop Scheduler Engine.

Implements Flexible Job Shop Scheduling Problem (FJSP):
- Each job = sequence of operations (from ProcessRoute of one OrderItem)
- Each operation can be processed on a subset of eligible machines
- Operations within a job must follow sequence (precedence constraint)
- Each machine can process at most one operation at a time (no-overlap)
- Objective: minimize makespan (max completion time across all operations)
"""

import uuid
from typing import Union

from ortools.sat.python import cp_model

from app.scheduler.models import (
    MachineInfo,
    OperationDef,
    ScheduledOp,
    SchedulingProblem,
    SchedulingResult,
)


class SchedulerEngine:
    """OR-Tools CP-SAT based Job Shop scheduler.

    This module is completely independent of FastAPI and SQLAlchemy.
    It operates on pure Python dataclasses and returns pure Python results.
    """

    def __init__(self, timeout_seconds: int = 30):
        self.timeout_seconds = timeout_seconds

    def solve(self, problem: SchedulingProblem) -> Union[SchedulingResult, None]:
        """Solve the scheduling problem.

        Args:
            problem: SchedulingProblem with machines and jobs (operations)

        Returns:
            SchedulingResult if feasible, None if infeasible
        """
        if not problem.jobs or not problem.machines:
            return SchedulingResult(
                schedule_run_id=str(uuid.uuid4())[:8],
                makespan=0.0,
                operations=[],
            )

        model = cp_model.CpModel()

        # Build lookup: operation -> list of (machine_id, duration) pairs
        # For each operation, create interval variables for each eligible machine
        # Group operations by job (order_item) for precedence constraints
        # Group by machine for no-overlap constraints

        machine_ids = [m.id for m in problem.machines]
        machine_name_map = {m.id: m.name for m in problem.machines}

        # Collect all operations per job
        jobs_by_id: dict[int, list[OperationDef]] = {}
        for op in problem.jobs:
            jobs_by_id.setdefault(op.job_id, []).append(op)

        # Sort operations within each job by sequence
        for job_id in jobs_by_id:
            jobs_by_id[job_id].sort(key=lambda x: x.sequence)

        # Create interval variables for each (operation, machine) pair
        # Key: (operation_index, machine_id) -> interval variable
        all_intervals: dict[tuple[int, int], cp_model.IntervalVar] = {}
        # Key: (operation_index, machine_id) -> presence bool var
        all_presences: dict[tuple[int, int], cp_model.BoolVar] = {}
        # For each operation, track the selected end time
        all_end_vars: dict[int, cp_model.IntVar] = {}
        # Track start and end for each operation index
        all_start_vars: dict[int, cp_model.IntVar] = {}

        # Scale durations to integers (OR-Tools CP-SAT requires integer domains)
        # Use 1-minute granularity
        def to_int(val: float) -> int:
            return int(round(val))

        op_index = 0
        for op in problem.jobs:
            dur = to_int(op.duration)
            if dur < 1:
                dur = 1

            op_starts = []
            op_ends = []
            op_presences = []
            machine_intervals = []

            for mid in op.eligible_machines:
                if mid not in machine_ids:
                    continue

                presence = model.NewBoolVar(f"p_{op_index}_{mid}")
                interval_start = model.NewIntVar(0, 1_000_000, f"s_{op_index}_{mid}")
                interval_end = model.NewIntVar(0, 1_000_000, f"e_{op_index}_{mid}")

                interval = model.NewOptionalIntervalVar(
                    interval_start, dur, interval_end, presence, f"i_{op_index}_{mid}"
                )

                all_intervals[(op_index, mid)] = interval
                all_presences[(op_index, mid)] = presence
                machine_intervals.append(interval)
                op_starts.append(interval_start)
                op_ends.append(interval_end)
                op_presences.append(presence)

            # Exactly one machine must be selected for each operation
            model.AddExactlyOne(op_presences)

            # Create master start/end vars for this operation
            master_start = model.NewIntVar(0, 1_000_000, f"ms_{op_index}")
            master_end = model.NewIntVar(0, 1_000_000, f"me_{op_index}")
            all_start_vars[op_index] = master_start
            all_end_vars[op_index] = master_end

            # Link master vars to selected machine's interval
            for i, mid in enumerate(op.eligible_machines):
                if mid not in machine_ids:
                    continue
                pres = all_presences[(op_index, mid)]
                model.Add(master_start == op_starts[i]).OnlyEnforceIf(pres)
                model.Add(master_end == op_ends[i]).OnlyEnforceIf(pres)

            op_index += 1

        # Precedence constraints: within each job, operation[i].end <= operation[i+1].start
        current_idx = 0
        for job_id, ops in jobs_by_id.items():
            for i in range(len(ops) - 1):
                model.Add(all_end_vars[current_idx + i] <= all_start_vars[current_idx + i + 1])
            current_idx += len(ops)

        # No-overlap constraints per machine
        for mid in machine_ids:
            intervals = []
            for op_idx in range(len(problem.jobs)):
                if (op_idx, mid) in all_intervals:
                    intervals.append(all_intervals[(op_idx, mid)])
            if intervals:
                model.AddNoOverlap(intervals)

        # Objective: minimize makespan
        makespan = model.NewIntVar(0, 1_000_000, "makespan")
        model.AddMaxEquality(makespan, list(all_end_vars.values()))
        model.Minimize(makespan)

        # Solve
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = self.timeout_seconds
        solver.parameters.num_search_workers = 4
        solver.parameters.linearization_level = 1

        status = solver.Solve(model)

        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            return None

        # Extract solution
        operations = []
        op_idx = 0
        for op in problem.jobs:
            selected_machine = None
            for mid in op.eligible_machines:
                if mid in machine_ids and solver.Value(all_presences[(op_idx, mid)]) == 1:
                    selected_machine = mid
                    break

            if selected_machine is not None:
                start = solver.Value(all_start_vars[op_idx])
                end = solver.Value(all_end_vars[op_idx])
                operations.append(
                    ScheduledOp(
                        job_id=op.job_id,
                        job_name=op.job_name,
                        operation_id=op.operation_id,
                        process_name=op.process_name,
                        sequence=op.sequence,
                        machine_id=selected_machine,
                        machine_name=machine_name_map.get(selected_machine, ""),
                        start=start,
                        end=end,
                    )
                )
            op_idx += 1

        return SchedulingResult(
            schedule_run_id=str(uuid.uuid4())[:8],
            makespan=float(solver.ObjectiveValue()),
            operations=operations,
        )
