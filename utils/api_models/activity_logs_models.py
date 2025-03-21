from typing import List
from pydantic import BaseModel
from enum import StrEnum
from enum import Enum
from typing import List
from pydantic import BaseModel


class Type(StrEnum):
    Title: str = "Title"
    Reservation: str = "Reservation"


class Details(BaseModel):
    field_name: str
    old_value: str | None
    new_value: str | None


class ActivityLogs(BaseModel):
    id: int
    object_id: int
    is_read: bool
    action: str
    type: Type
    created_date: str
    details: List[Details]
    created_by: str
    client_name: str | None
    title_name: str | None
    pool_name: str | None
    client_job_identifier: str | None
    event_name: str | None


class ActivityLogsResponse(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: List[ActivityLogs]


class ActivityLogsCount(BaseModel):
    unread_logs_count: int
