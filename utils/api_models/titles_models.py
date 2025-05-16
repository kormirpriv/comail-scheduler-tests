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
    Marketing_Mail = "Marketing_Mail"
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


class AccountType(str, Enum):
    TRUST = "Trust"
    DEBIT = "Debit"


class RateType(str, Enum):
    REGULAR = "Regular"
    NON_PROFIT = "Non-Profit"


class PrePrinted(str, Enum):
    PRE_PRINTED = "Pre-Printed"
    DATA_FILE = "Data-File"


class ImbSource(str, Enum):
    IN_FILE = "In File"
    CLIENT_MANAGED = "Client Managed"
    ENRU_MANAGED = "Enru Managed"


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
    publisher: str | None
    average_quantity: int | None
    frequency_per_year: str | None
    co_mail_pool_name: str | None
    trim_size: str | None
    thickness: str | None
    permit_number: str | None
    permit_crid_linked_to_permit_number: str | None
    post_office_city: str | None
    state: str | None
    zip4: str | None
    eps_account_number: str | None
    eps_account_type: AccountType | None
    rate_type: RateType | None
    mail_owner_name: str | None
    mail_owner_mid: str | None
    mail_owner_crid: str | None
    mail_piece_imb_company_name: str | None
    mail_piece_imb_mid: str | None
    mail_piece_imb_crid: str | None
    has_inkjet_window: bool | None
    pre_printed: PrePrinted | None
    imb_serial_number_source: ImbSource | None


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
    title: str | None
    alpha_code: str | None
    mail_class: TitleMailClass | None
    origin: str | None
    publisher: str | None
    average_quantity: int | None
    frequency_per_year: str | None
    co_mail_pool_name: str | None
    trim_size: str | None
    thickness: str | None
    permit_number: str | None
    permit_crid_linked_to_permit_number: str | None
    post_office_city: str | None
    state: str | None
    zip4: str | None
    eps_account_number: str | None
    eps_account_type: AccountType | None
    rate_type: RateType | None
    mail_owner_name: str | None
    mail_owner_mid: str | None
    mail_owner_crid: str | None
    mail_piece_imb_company_name: str | None
    mail_piece_imb_mid: str | None
    mail_piece_imb_crid: str | None
    has_inkjet_window: bool | None
    pre_printed: PrePrinted | None
    imb_serial_number_source: ImbSource | None
