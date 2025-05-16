from faker import Faker

from utils.api_models.titles_models import (
    Title,
    StatusEnum,
    TitleMailClass,
    CreateTitleResponse,
    RateType,
    PrePrinted,
    AccountType,
    ImbSource,
)
from tests.helpers import *


export_file_column_names = [
    "Client Name",
    "Title Name",
    "Title ID",
    "Co-Mail Alpha Code",
    "Mail Class",
    "Origin",
]


def validate_json_response_with_params(data: list[Title], params: dict) -> list[str]:

    errors = []

    def validate_status(status: str) -> list[str]:
        if status.lower() != "active":
            if data:
                return [f"Returned result for non-active status "]
        else:
            return [
                f"Item {item.id} has status '{item.status}', expected '{status}'"
                for item in data
                if item.status != status
            ]

    if "search" in params:
        search_validation = validate_search(
            response=data,
            search_term=params["search"].lower(),
            fields_to_check=[
                "title",
                "alpha_code",
                "mail_class",
                "origin",
                "customer.name",
            ],
        )
        if search_validation:
            errors.extend(search_validation)
    if "status" in params:
        status_validation = validate_status(status=params["status"])
        if status_validation:
            errors.extend(status_validation)
    if "page_size" in params:
        page_size_validation = validate_page_size(
            response=data, page_size=params["page_size"]
        )
        if page_size_validation:
            errors.extend(page_size_validation)
    if "order_by" in params:
        order_by_validation = validate_order_by(
            response=data,
            order_by=params["order_by"],
            field_extractors={
                "customer__name": lambda item: item.customer.name,
                "title": lambda item: item.title,
                "mail_class": lambda item: item.mail_class,
                "alpha_code": lambda item: item.alpha_code,
            },
        )
        if order_by_validation:
            errors.extend(order_by_validation)

    return errors


def title_data_factory() -> dict:
    faker = Faker()
    data = {
        "status": StatusEnum.ACTIVE.value,
        "title": f"test-title-{faker.unique.uuid4()}",
        "alpha_code": "abc",
        "mail_class": TitleMailClass.Marketing_Mail.value,
        "origin": faker.word(),
        "publisher": faker.word(),
        "average_quantity": faker.random_int(min=1, max=10000),
        "frequency_per_year": faker.random_int(min=1, max=12),
        "co_mail_pool_name": faker.word(),
        "trim_size": faker.random_int(min=1, max=10),
        "thickness": faker.random_int(min=1, max=10),
        "permit_number": faker.random_int(min=10, max=10),
        "periodical_usps_number": faker.random_int(min=1, max=10),
        "permit_crid_linked_to_permit_number": faker.random_int(min=1, max=10),
        "post_office_city": faker.word(),
        "state": faker.word(),
        "zip4": faker.zipcode_plus4(),
        "eps_account_number": faker.numerify(text="##########"),
        "eps_account_type": AccountType.TRUST.value,
        "rate_type": RateType.REGULAR.value,
        "non_profit_authorization_number": faker.random_int(min=1, max=10),
        "mail_owner_name": faker.word(),
        "mail_owner_mid": faker.random_int(min=1, max=10),
        "mail_owner_crid": faker.random_int(min=1, max=10),
        "mail_piece_imb_company_name": faker.word(),
        "mail_piece_imb_mid": faker.random_int(min=1, max=10),
        "mail_piece_imb_crid": faker.random_int(min=1, max=10),
        "has_inkjet_window": faker.boolean(),
        "pre_printed": PrePrinted.PRE_PRINTED.value,
        "imb_serial_number_source": ImbSource.IN_FILE.value,
    }
    return data
