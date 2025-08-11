from typing import List

from pydantic import BaseModel


class Version(BaseModel):
    id: int
    client_name: str
    title_name: str
    pool_type: str
    version_id: str
    job_number: str
    estimated_weight: float
    verified_weight: float | None
    estimated_ad_percent: float
    verified_ad_percent: float | None
    mail_class: str
    poly: bool
    plant: str
    caps_customer_ref_id: str
    non_profit: bool
    created_date: str
    updated_date: str
    locked: bool
    verified_weight_unlocked: bool
    verified_ad_percent_unlocked: bool


class VersionsResponse(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: List[Version]
