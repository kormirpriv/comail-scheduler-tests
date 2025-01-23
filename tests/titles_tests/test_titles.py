import logging
from typing import List
import pytest
import os
from pydantic import ValidationError
from utils.api_client import APIClient
from .model import TitlesResponse, Title, Customer

logger = logging.getLogger(__name__)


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
        if values != sorted(values, key=lambda x: x.replace('-', '').replace(' ', '').lower()):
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


class TestTitles:

    @pytest.mark.test_case_id("15282")
    def test_upload_titles(self, api_client: APIClient):
        filepath = os.path.join("data", "Customer_Data_Master_correct_mail_class.xlsx")
        endpoint = "titles/upload/from-file/"

        with open(filepath, "rb") as f:
            file = {"file_uploaded": f}
            response = api_client.post(endpoint, files=file)

        assert (
            response.status_code == 201
        ), f"Unexpected status code: {response.status_code}"

    @pytest.mark.test_case_id("15400")
    def test_upload_titles_empty(self, api_client: APIClient):
        filepath = os.path.join("data", "Customer_Data_empty.xlsx")
        endpoint = "titles/upload/from-file/"

        with open(filepath, "rb") as f:
            file = {"file_uploaded": f}
            response = api_client.post(endpoint, files=file)

        assert (
            response.status_code == 400
        ), f"Unexpected status code: {response.status_code}"

    @pytest.mark.test_case_id("15280")
    def test_get_titles(self, api_client: APIClient):
        endpoint = "titles/"
        response = api_client.get(endpoint)

        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

        try:
            titles = TitlesResponse(**response.json())
            assert titles.results != []
        except (AssertionError, ValidationError) as e:
            logger.error(f"Unexpected response for title:{e}")
            raise AssertionError(e)

    @pytest.mark.parametrize(
        "params",
        [
            {"search": "EMEDCO"},
            {"order_by": "customer__name"},
            {"order_by": "alpha_code"},
            {"order_by": "mail_class"},
            {"order_by": "title"},
            {"status": "Active"},
            {"page": 2},
            {"page_size": 30},
            {"search": "EBG", "status": "Active"},
            {"search": "Marketing_Mail", "order_by": "customer__name"},
            {"search": "COSTCO", "order_by": "title", "page_size": 12},
            {
                "search": "Quad Martinsburg",
                "order_by": "customer__name",
                "page_size": 17,
                "status": "Active",
            },
        ],
    )
    @pytest.mark.test_case_id("15472")
    def test_get_titles_with_params(self, api_client: APIClient, params: dict | None):
        endpoint = "titles/"
        response = api_client.get(endpoint, params=params)

        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

        try:
            titles = TitlesResponse(**response.json())
            assert titles.results != []
        except (AssertionError, ValidationError) as e:
            logger.error(f"Unexpected response for title:{e}")
            raise AssertionError(e)

        errors = validate_json_response_with_params(
            TitlesResponse(**response.json()).results, params
        )
        assert errors == [], logger.info(f"Get titles/ failed with params {params}")
