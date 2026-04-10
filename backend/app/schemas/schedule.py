from pydantic import BaseModel


class ScheduledOperationResponse(BaseModel):
    id: int
    order_item_id: int
    process_def_id: int
    machine_id: int
    start_time: float
    end_time: float
    sequence: int
    schedule_run_id: str
    order_item_name: str = ""
    process_name: str = ""
    machine_name: str = ""
    customer: str = ""

    class Config:
        from_attributes = True


class ScheduleRunRequest(BaseModel):
    pass


class ScheduleResponse(BaseModel):
    schedule_run_id: str
    makespan: float
    operations: list[ScheduledOperationResponse]
