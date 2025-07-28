from typing import List
from pydantic import BaseModel, conint


class PoolWeekGroup(BaseModel):
    id: int
    year: conint(ge=1970, le=2100)
    week: conint(ge=0, le=53)


class PoolWeek(BaseModel):
    id: int
    created_by: str
    created_date: str
    updated_by: str
    updated_date: str
    pool_type: str
    pool_name: str
    pool_job_number: int
    newsstand_week: int
    presort_ready_date: str
    product_due: str
    pool_start: str
    start_date: str
    end_date: str
    start_in_home_date: str
    end_in_home_date: str
    group: int


class PoolWeeksResponse(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: List[PoolWeek]
