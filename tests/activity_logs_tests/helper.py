import copy
import logging

import pytest

from tests.helpers import validate_search, validate_page_size, validate_order_by
from tests.titles_tests.helpers import title_data_factory
from utils.api_models.activity_logs_models import (
    ActivityLogsResponse,
    Type,
    ActivityLogsCount,
    ActivityLogs,
)


logger = logging.getLogger(__name__)


def validate_json_response_with_params(
    data: list[ActivityLogs], params: dict
) -> list[str]:

    errors = []

    def validate_type(type: str) -> list[str]:
        return [
            f"Item {item.id} has status '{item.type}', expected '{type}'"
            for item in data
            if item.type != type
        ]

    def validate_is_read(is_read: str) -> list[str]:
        return [
            f"Item {item.id} has status '{item.is_read}', expected '{is_read}'"
            for item in data
            if item.is_read != is_read
        ]

    if "search" in params:
        search_validation = validate_search(
            response=data,
            search_term=params["search"].lower(),
            fields_to_check=[
                "type",
                "client_name",
                "title_name",
                "created_date",
                "action",
                "pool_name",
                "client_job_identifier",
                "event_name",
            ],
        )
        if search_validation:
            errors.append(search_validation)
    if "type" in params:
        status_validation = validate_type(type=params["type"])
        if status_validation:
            errors.append(status_validation)
    if "is_read" in params:
        is_read_validation = validate_is_read(is_read=params["is_read"])
        if is_read_validation:
            errors.append(is_read_validation)
    if "page_size" in params:
        page_size_validation = validate_page_size(
            response=data, page_size=params["page_size"]
        )
        if page_size_validation:
            errors.append(page_size_validation)
    if "order_by" in params:
        order_by_validation = validate_order_by(
            response=data,
            order_by=params["order_by"],
            field_extractors={
                "customer__name": lambda item: item.customer.name,
                "type": lambda item: item.type,
                "client_name": lambda item: item.client_name,
                "title_name": lambda item: item.title_name,
                "created_date": lambda item: item.created_date,
                "action": lambda item: item.action,
                "pool_name": lambda item: item.pool_name,
                "client_job_identifier": lambda item: item.client_job_identifier,
                "event_name": lambda item: item.event_name,
            },
        )
        if order_by_validation:
            errors.append(order_by_validation)

    return errors
