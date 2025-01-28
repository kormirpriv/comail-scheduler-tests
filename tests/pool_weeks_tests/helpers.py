from datetime import datetime
from typing import List
from utils.api_models.pool_weeks_models import PoolWeek
from tests.helpers import *


def validate_json_response_with_params(
    pool_weeks: List[PoolWeek], params: dict
) -> list:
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

    return errors


def validate_date_range_filtering(
    pool_weeks: List[PoolWeek],
    field: str,
    params: dict,
) -> list:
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
