from typing import List
from utils.api_models.titles_models import Title
from tests.helpers import *


def validate_json_response_with_params(data: List[Title], params: dict) -> list:

    errors = []

    def validate_status(status: str) -> list:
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
            errors.append(search_validation)
    if "status" in params:
        status_validation = validate_status(status=params["status"])
        if status_validation:
            errors.append(status_validation)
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
                "title": lambda item: item.title,
                "mail_class": lambda item: item.mail_class,
                "alpha_code": lambda item: item.alpha_code,
            },
        )
        if order_by_validation:
            errors.append(order_by_validation)

    return errors
