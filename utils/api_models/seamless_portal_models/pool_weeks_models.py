from typing import List

from pydantic import BaseModel


class VersionFile(BaseModel):
    id: int
    filename: str
    file_status: str


class PoolWeek(BaseModel):
    id: int
    year: int
    week: int
    versions_files: list[VersionFile] | list[None]
    pool_week_status: str
