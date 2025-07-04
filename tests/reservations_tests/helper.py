from faker import Faker

from tests.helpers import (
    validate_search,
    validate_field,
    validate_page_size,
    validate_order_by,
)
from utils.api_models.reservations_models import Reservation, ReservationStatus
from utils.api_models.reservation_import_models import (
    ReservationImport,
    ReservationImportResponse,
)


export_file_column_names = [
    "Pool Name",
    "Origin",
    "Status",
    "Pool Start Date",
    "In Home Start Date",
    "Files Due Date",
    "Print Product Due Date",
    "Reservation #",
    "Client Name",
    "Title Name",
    "Client Job #",
    "Co-Mail Alpha Code",
    "Mail Class",
    "Number of Versions",
    "Event/Issue Name",
    "Poly",
    "Quantity",
    "Thickness (in)",
    "Height (in)",
    "Width (in)",
    "Weight (lbs)",
    "Client's Account Manager",
    "Date Modified",
]


def validate_json_response_with_params(
    reservations: list[Reservation], params: dict
) -> list[str]:

    errors = []

    if "search" in params:
        search_validation = validate_search(
            response=reservations,
            search_term=str(params["search"]).lower(),
            fields_to_check=[
                "status",
                "pool_week.pool_name",
                "title.customer.name",
                "client_job_identifier",
                "title.title",
            ],
        )
        if search_validation:
            errors.append(search_validation)
    if any(
        field in params
        for field in ["pool_week__pool_name", "newsstand_week", "pool_type"]
    ):
        status_validation = validate_field(
            response=reservations,
            query_params=params,
            fields_to_check=["pool_name", "newsstand_week", "pool_type"],
        )
        if status_validation:
            errors.append(status_validation)
    if "page_size" in params:
        page_size_validation = validate_page_size(
            response=reservations, page_size=params["page_size"]
        )
        if page_size_validation:
            errors.append(page_size_validation)
    if "order_by" in params:
        order_by_validation = validate_order_by(
            response=reservations,
            order_by=params["order_by"],
            field_extractors={
                "pool_week__pool_name": lambda item: item.pool_week.pool_name,
                "pool_week__pool_start": lambda item: item.pool_week.pool_start,
                "pool_type": lambda item: item.pool_week.pool_type,
                "pool_week__presort_ready_date": lambda item: item.pool_week.presort_ready_date,
                "pool_week__product_due": lambda item: item.pool_week.product_due,
                "title__customer__name": lambda item: item.title.customer.name,
                "title__alpha_code": lambda item: item.title.alpha_code,
                "client_job_identifier": lambda item: item.client_job_identifier,
                "title__title": lambda item: item.title.title,
                "number_of_versions": lambda item: item.number_of_versions,
                "status": lambda item: item.status,
                "quantity": lambda item: item.quantity,
                "updated_date": lambda item: item.updated_date,
                "id": lambda item: item.id,
            },
        )
        if order_by_validation:
            errors.append(order_by_validation)

    return errors


def validate_json_import_files_response_with_params(
    reservations: list[ReservationImport], params: dict
) -> list[str]:

    errors = []

    if "page_size" in params:
        page_size_validation = validate_page_size(
            response=reservations, page_size=params["page_size"]
        )
        if page_size_validation:
            errors.append(page_size_validation)
    if "order_by" in params:
        order_by_validation = validate_order_by(
            response=reservations,
            order_by=params["order_by"],
            field_extractors={
                "filename": lambda item: item.filename,
                "number_of_reservations": lambda item: item.number_of_reservations,
                "created_by": lambda item: item.created_by,
                "created_date": lambda item: item.created_date,
                "approved_by": lambda item: item.approved_by,
                "approved_date": lambda item: item.approved_date,
            },
        )
        if order_by_validation:
            errors.append(order_by_validation)

    return errors


def reservation_data_factory() -> dict:
    faker = Faker()
    data = {
        "client_job_identifier": faker.word(),
        "event_name": faker.word(),
        "number_of_versions": faker.pyint(),
        "quantity": faker.random_int(min=1, max=100),
        "thickness": faker.pyfloat(left_digits=3, right_digits=2, positive=True),
        "height": faker.pyfloat(left_digits=3, right_digits=2, positive=True),
        "width": faker.pyfloat(left_digits=3, right_digits=2, positive=True),
        "weight": faker.pyfloat(left_digits=3, right_digits=2, positive=True),
        "status": ReservationStatus.PENDING.value,
        "poly": "None",
        "client_account_manager": faker.word(),
        "title": None,
        "pool_week": None,
    }
    return data
