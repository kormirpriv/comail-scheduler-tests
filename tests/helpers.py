from logging import getLogger
from typing import Type, Set, TypeVar
import re

from faker import Faker
from pydantic import BaseModel, ValidationError
from utils.api_client import APIClient  # Assuming APIClient is defined elsewhere
from utils.api_models.titles_models import TitlesResponse

T = TypeVar("T", bound=BaseModel)
logger = getLogger(__name__)


def validate_search(response, search_term: str, fields_to_check) -> list[str]:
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


def validate_field(response, query_params, fields_to_check) -> list[str]:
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


def validate_page_size(response, page_size: int) -> list[str]:
    if len(response) > page_size:
        return [
            f"Page size validation failed. Expected <= {page_size}, got {len(response)}"
        ]
    return []


def validate_order_by(response, order_by: str, field_extractors) -> list[str]:
    # Check if the provided order_by field is valid
    if order_by not in field_extractors:
        return [f"Order by field '{order_by}' is not supported."]

    # Extract values based on the order_by field
    try:
        extractor = field_extractors[order_by]
        values = [extractor(item) for item in response]
    except AttributeError as e:
        return [f"Error extracting values for field '{order_by}': {e}"]

    sorted_values = sorted(
        values,
        key=lambda s: (
            (
                0
                if str(s).strip() == ""
                else 1 if str(s).isdigit() else 2 if re.match(r"^\d", str(s)) else 3
            ),
            [
                int(t) if t.isdigit() else t
                for t in re.split(r"(\d+)", re.sub(r"[-_ ]", "", str(s)).lower())
            ],
        ),
    )

    if values != sorted_values:
        return [f"Order by {order_by} failed. Items are not sorted."]

    return []


def validate_pagination(
    api_client: APIClient, endpoint: str, response_model: Type[T]
) -> list[str]:
    errors: list[str] = []
    previous: Set[str] = set()
    next_url = endpoint
    i = 1

    while next_url:

        response = api_client.get(endpoint=endpoint, params={"page": i})
        if response.status_code != 200:
            errors.append(
                f"Request to {next_url} failed with status {response.status_code}"
            )
            break

        try:
            response_data = response_model(**response.json())
        except ValidationError as e:
            errors.append(f"Response validation failed at {next_url}: {e}")
            break

        current_ids = {item.id for item in response_data.results}
        if current_ids == previous:
            logger.info(
                f"Pagination failed. Found the same elements as in the previous page. Endpoint: {next_url}, "
            )
            errors.append(f"Duplicate results found on page with URL {next_url}")
        previous = current_ids

        next_url = response_data.next

        i += 1

    return errors


def extract_ids_from_nested_fields(data: dict, keys: list[str]):
    for v in data.values():
        for k in keys:
            if isinstance(v.get(k), dict) and "id" in v[k]:
                v[k] = v[k]["id"]
