from typing import List
from .model import Title


def validate_json_response_with_params(data: List[Title], params: dict) -> list:

    errors = []

    def validate_search(search_term: str) -> list:
        errors = []
        for item in data:
            fields_to_check = [
                item.title,
                item.alpha_code,
                item.mail_class,
                item.origin,
                item.customer.name,
            ]

            if not any(
                search_term.lower() in str(field).lower()
                for field in fields_to_check
                if field
            ):
                errors.append(
                    f"Item {item.id} does not match the search term '{search_term}' in any of the fields"
                )
        return errors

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

    def validate_page_size(page_size: int) -> list:
        if len(data) > page_size:
            return [
                f"Page size validation failed. Expected <= {page_size}, got {len(data)}"
            ]
        return []

    def validate_order_by(order_by: str) -> list:
        # Define a mapping of order_by fields to the corresponding value extractors
        field_extractors = {
            "customer__name": lambda item: item.customer.name,
            "title": lambda item: item.title,
            "mail_class": lambda item: item.mail_class,
            "alpha_code": lambda item: item.alpha_code,
        }

        # Check if the provided order_by field is valid
        if order_by not in field_extractors:
            return [f"Order by field '{order_by}' is not supported."]

        # Extract values based on the order_by field
        try:
            extractor = field_extractors[order_by]
            values = [extractor(item) for item in data]
        except AttributeError as e:
            return [f"Error extracting values for field '{order_by}': {e}"]

        # Validate sorting
        if values != sorted(
            values, key=lambda x: x.replace("-", "").replace(" ", "").lower()
        ):
            return [f"Order by {order_by} failed. Items are not sorted."]

        return []

    if "search" in params:
        search_validation = validate_search(search_term=params["search"].lower())
        if search_validation:
            errors.append(search_validation)
    if "status" in params:
        status_validation = validate_status(status=params["status"])
        if status_validation:
            errors.append(status_validation)
    if "page_size" in params:
        page_size_validation = validate_page_size(page_size=params["page_size"])
        if page_size_validation:
            errors.append(page_size_validation)
    if "order_by" in params:
        order_by_validation = validate_order_by(order_by=params["order_by"])
        if order_by_validation:
            errors.append(order_by_validation)

    return errors
