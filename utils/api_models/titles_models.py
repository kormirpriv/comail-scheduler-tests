from typing import List
from pydantic import BaseModel
from enum import StrEnum
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, field_validator


class TitleStatus(StrEnum):
    Active = "Active"
    Inactive = "Inactive"
    Onboarding = "Onboarding"
    Draft = "Draft"


class TitleMailClass(StrEnum):
    Periodical = "Periodical"
    Marketing_Mall = "Marketing Mall"
    BPM = "BPM"


class Customer(BaseModel):
    name: str


class AccessedBy(BaseModel):
    name: str
    id: int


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
    title: str | None
    alpha_code: str | None
    mail_class: str | None
    origin: str | None


class TitlesResponse(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: List[Title]


class CreateTitleResponse(BaseModel):
    id: int
    customer: int
    accessed_by: int
    status: StatusEnum
    title: Optional[str]
    alpha_code: Optional[str]
    mail_class: Optional[str]
    origin: Optional[str]
    publisher: Optional[str]
    average_quantity: Optional[int]
    frequency_per_year: Optional[str]
    co_mail_pool_name: Optional[str]
    trim_size: Optional[str]
    thickness: Optional[str]
    permit_number: Optional[str]
    permit_crid_linked_to_permit_number: Optional[str]
    post_office_city: Optional[str]
    state: Optional[str]
    zip4: Optional[str]
    eps_account_number: Optional[str]
    eps_account_type: Optional[str]
    rate_type: Optional[str]
    mail_owner_name: Optional[str]
    mail_owner_mid: Optional[str]
    mail_owner_crid: Optional[str]
    mail_piece_imb_company_name: Optional[str]
    mail_piece_imb_mid: Optional[str]
    mail_piece_imb_crid: Optional[str]
    has_inkjet_window: Optional[bool]
    pre_printed: Optional[str]
    imb_serial_number_source: Optional[str]
