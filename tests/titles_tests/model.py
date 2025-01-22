from typing import List

from pydantic import BaseModel


class Customer(BaseModel):
    name: str


class AccessedBy(BaseModel):
    name: str


class Title(BaseModel):
    id: int
    customer: Customer
    accessed_by: AccessedBy
    created_by: str
    created_date: str
    updated_by: str
    updated_date: str
    status: str
    title: str
    alpha_code: str
    mail_class: str
    origin: str | None


class TitlesResponse(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: List[Title]
