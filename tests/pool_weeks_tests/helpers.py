from typing import List
from utils.api_models.pool_weeks_models import PoolWeeksResponse, PoolWeek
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

    return errors
