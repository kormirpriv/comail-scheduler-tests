from pydantic import BaseModel


def validate_search(response, search_term: str, fields_to_check) -> list:
    errors = []

    for item in response:
        fields = []

        for field in fields_to_check:
            # For handling nested fields
            value = item
            for key in field.split("."):
                if isinstance(value, BaseModel):
                    value = getattr(value, key)
                elif isinstance(value, dict):
                    value = value.get(key)
            fields.append(value)
        if not any(
            search_term.lower() in str(field).lower() for field in fields if field
        ):
            errors.append(
                f"Item {item.id} does not match the search term '{search_term}' in any of the fields"
            )

    return errors


def validate_field(response, query_params, fields_to_check) -> list:
    valid_fields = {field for field in query_params.keys() if field in fields_to_check}

    for item in response:
        for field in valid_fields:
            # Compare case-insensitively
            if (
                str(getattr(item, field)).lower()
                != str(query_params.get(field, "")).lower()
            ):
                return [
                    f"Validation failed for item: {item}. "
                    f"Expected {field}={query_params.get(field)}, but got {getattr(item, field)}"
                ]

    return []


def validate_page_size(response, page_size: int) -> list:
    if len(response) > page_size:
        return [
            f"Page size validation failed. Expected <= {page_size}, got {len(response)}"
        ]
    return []


def validate_order_by(response, order_by: str, field_extractors) -> list:
    # Check if the provided order_by field is valid
    if order_by not in field_extractors:
        return [f"Order by field '{order_by}' is not supported."]

    # Extract values based on the order_by field
    try:
        extractor = field_extractors[order_by]
        values = [extractor(item) for item in response]
    except AttributeError as e:
        return [f"Error extracting values for field '{order_by}': {e}"]

    # Validate sorting
    if values != sorted(
        values, key=lambda x: str(x).replace("-", "").replace(" ", "").lower()
    ):
        return [f"Order by {order_by} failed. Items are not sorted."]

    return []
