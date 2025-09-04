from enum import Enum, StrEnum
from typing import List

from pydantic import BaseModel

from utils.api_models.pool_weeks_models import PoolWeek
from utils.api_models.titles_models import Title


class ReservationStatus(StrEnum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    NEW = "NEW"
    COMPLETED = "COMPLETED"
    CANCELED = "CANCELED"


class Reservation(BaseModel):
    id: int
    title: Title
    pool_week: PoolWeek
    created_date: str
    updated_date: str
    covers_count: int
    attachments_count: int
    notes_count: int
    client_job_identifier: str | None
    event_name: str
    number_of_versions: int
    origin: str | None
    quantity: int
    thickness: float
    height: float
    width: float
    weight: float
    status: str
    poly: str
    client_account_manager: str | None
    final_origin: str | None
    plant: int | None


class ReservationShort(BaseModel):
    id: int
    title: int
    pool_week: int
    created_date: str
    updated_date: str
    client_job_identifier: str | None
    event_name: str
    number_of_versions: int
    origin: str | None
    quantity: int
    thickness: float
    height: float
    width: float
    weight: float
    status: str
    poly: str
    client_account_manager: str | None


class ReservationResponse(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: List[Reservation]


class ReservationFile(BaseModel):
    id: int
    filename: str
    local_file_path: str
    created_by: str
    created_date: str
    updated_by: str
    updated_date: str
    path: str
    type: str
    reservation: int


class ReservationNote(BaseModel):
    id: int
    created_by: str
    created_date: str
    updated_by: str
    updated_date: str
    note: str
    reservation: int
