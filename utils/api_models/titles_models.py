from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, field_validator


class Customer(BaseModel):
    name: str


class AccessedBy(BaseModel):
    name: str


class StatusEnum(str, Enum):
    ACTIVE = "Active"
    INACTIVE = "Inactive"
    ONBOARDING = "Onboarding"
    DRAFT = "Draft"


class Title(BaseModel):
    id: int
    customer: Customer
    accessed_by: AccessedBy
    created_by: str
    created_date: str
    updated_by: str
    updated_date: str
    status: StatusEnum
    title: Optional[str]
    alpha_code: Optional[str]
    mail_class: Optional[str]
    origin: str | None

    @field_validator("title", "alpha_code", "mail_class", mode="before")
    def check_draft_fields(cls, value, values):
        status = values.data.get("status")
        if status in [StatusEnum.DRAFT, StatusEnum.ONBOARDING]:
            return value
        if value is None:
            raise ValueError(
                f"{values.get('field').name} cannot be None when status is not {StatusEnum.DRAFT} or {StatusEnum.ONBOARDING}"
            )
        return value


class TitlesResponse(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: List[Title]
