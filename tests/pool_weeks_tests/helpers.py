import copy
from datetime import datetime

from faker import Faker

from tests.conftest import get_all_items
from utils.api_models.pool_weeks_models import PoolWeek, PoolWeeksResponse
from tests.helpers import *
from logging import config, getLogger

logger = getLogger(__name__)


def validate_json_response_with_params(
    pool_weeks: list[PoolWeek], params: dict[str, str | int]
) -> list[str]:
    errors = []

    if "search" in params:
        search_validation = validate_search(
            response=pool_weeks,
            search_term=str(params["search"]).lower(),
            fields_to_check=[
                "pool_name",
                "pool_type",
                "newsstand_week",
                "presort_ready_date",
                "product_due",
                "pool_start",
                "start_date",
                "start_in_home_date",
            ],
        )
        if search_validation:
            errors.append(search_validation)
    if any(field in params for field in ["pool_name", "newsstand_week", "pool_type"]):
        status_validation = validate_field(
            response=pool_weeks,
            query_params=params,
            fields_to_check=["pool_name", "newsstand_week", "pool_type"],
        )
        if status_validation:
            errors.append(status_validation)
    if "page_size" in params:
        page_size_validation = validate_page_size(
            response=pool_weeks, page_size=params["page_size"]
        )
        if page_size_validation:
            errors.append(page_size_validation)
    if "order_by" in params:
        order_by_validation = validate_order_by(
            response=pool_weeks,
            order_by=params["order_by"],
            field_extractors={
                "pool_name": lambda item: item.pool_name,
                "pool_type": lambda item: item.pool_type,
                "newsstand_week": lambda item: item.newsstand_week,
                "presort_ready_date": lambda item: item.presort_ready_date,
            },
        )
        if order_by_validation:
            errors.append(order_by_validation)
    if "pool_start__range" in params:
        date_range_filtering_errors = validate_date_range_filtering(
            pool_weeks=pool_weeks, field="pool_start", params=params
        )
        if date_range_filtering_errors:
            errors.append(date_range_filtering_errors)
    if "start_in_home_date__range" in params:
        date_range_filtering_errors = validate_date_range_filtering(
            pool_weeks=pool_weeks, field="start_in_home_date", params=params
        )
        if date_range_filtering_errors:
            errors.append(date_range_filtering_errors)
    if "pool_start__month" or "pool_start__year" in params:
        date_filtering_errors = validate_date_filtering(
            pool_weeks=pool_weeks,
            year=params["pool_start__year"] if "pool_start__year" in params else None,
            month=(
                params["pool_start__month"] if "pool_start__month" in params else None
            ),
            field="pool_start",
        )
        if date_filtering_errors:
            errors.append(date_filtering_errors)
    if "start_in_home_date__month" or "start_in_home_date__year" in params:
        date_filtering_errors = validate_date_filtering(
            pool_weeks=pool_weeks,
            year=(
                params["start_in_home_date__year"]
                if "start_in_home_date__year" in params
                else None
            ),
            month=(
                params["start_in_home_date__month"]
                if "start_in_home_date__month" in params
                else None
            ),
            field="start_in_home_date",
        )
        if date_filtering_errors:
            errors.append(date_filtering_errors)

    return errors


def validate_date_range_filtering(
    pool_weeks: list[PoolWeek],
    field: str,
    params: dict,
) -> list[str]:
    errors = []

    start_date = datetime.strptime(
        list(params.values())[0].split(",")[0], "%Y-%m-%d"
    ).date()
    end_date = datetime.strptime(
        list(params.values())[0].split(",")[1], "%Y-%m-%d"
    ).date()

    for pool_week in pool_weeks:
        if field == "pool_start":
            date = datetime.strptime(pool_week.pool_start, "%Y-%m-%d").date()
        else:
            date = datetime.strptime(pool_week.start_in_home_date, "%Y-%m-%d").date()
        if not start_date <= date <= end_date:
            errors.append(f"{date} not in the selected range.")
    return errors


def validate_date_filtering(
    pool_weeks: list[PoolWeek], year: int | None, month: int | None, field: str
) -> list[str]:
    errors = []
    for pool_week in pool_weeks:
        if field == "pool_start":
            date = datetime.strptime(pool_week.pool_start, "%Y-%m-%d")
        else:
            date = datetime.strptime(pool_week.start_in_home_date, "%Y-%m-%d")
        if year and date.year != year:
            errors.append(f"{date} not in the selected range.")
        if month and date.month != month:
            errors.append(f"{date} not in the selected range.")
    return errors


def pool_week_data_factory() -> dict:
    faker = Faker()
    data = {
        "created_by": faker.email(),
        "updated_by": faker.email(),
        "pool_type": "MXD",
        "pool_name": f"pool-{faker.unique.uuid4()[:20]}",
        "pool_job_number": faker.pyint(),
        "newsstand_week": faker.pyint(min_value=1, max_value=54),
        "presort_ready_date": faker.date(),
        "product_due": faker.date(),
        "pool_start": faker.date(),
        "start_date": faker.date(),
        "end_date": faker.date(),
        "start_in_home_date": faker.date(),
        "end_in_home_date": faker.date(),
        "group": faker.pyint(min_value=1, max_value=52),
    }
    return data
