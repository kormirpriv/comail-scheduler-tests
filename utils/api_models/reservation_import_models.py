from enum import Enum, StrEnum
from typing import List

from pydantic import BaseModel

from utils.api_models.pool_weeks_models import PoolWeek
from utils.api_models.titles_models import Title


class ReservationImport(BaseModel):
    id: int
    number_of_reservations: int
    is_approved: bool
    created_by: str
    created_date: str
    updated_by: str
    updated_date: str
    filename: str
    approved_by: str | None
    approved_date: str | None


class ReservationImportResponse(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: List[ReservationImport]
