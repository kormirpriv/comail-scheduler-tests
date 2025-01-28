import logging
import pytest
import os
from pydantic import ValidationError
from utils.api_client import APIClient
from utils.api_models.pool_weeks_models import PoolWeeksResponse
from tests.pool_weeks_tests.helpers import validate_json_response_with_params

logger = logging.getLogger(__name__)


class TestPoolWeeks:

    @pytest.mark.test_case_id("15284")
    def test_upload_pool_weeks(self, api_client: APIClient):
        filepath = os.path.join("data", "pool_weeks.xlsx")
        endpoint = "pool-weeks/upload/from-file/"

        with open(filepath, "rb") as f:
            file = {"file_uploaded": f}
            response = api_client.post(endpoint, files=file)

        assert (
            response.status_code == 201
        ), f"Unexpected status code: {response.status_code}"

    @pytest.mark.test_case_id("15525")
    def test_upload_pool_weeks_empty(self, api_client: APIClient):
        filepath = os.path.join("data", "pool_weeks_empty.xlsx")
        endpoint = "pool-weeks/upload/from-file/"

        with open(filepath, "rb") as f:
            file = {"file_uploaded": f}
            response = api_client.post(endpoint, files=file)

        assert (
            response.status_code == 400
        ), f"Unexpected status code: {response.status_code}"

    @pytest.mark.test_case_id("15285")
    def test_get_pool_weeks(self, api_client: APIClient):
        endpoint = "pool-weeks/"
        response = api_client.get(endpoint)

        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

        try:
            pool = PoolWeeksResponse(**response.json())
            assert pool.results != [], f"Empty pool weeks"
        except (AssertionError, ValidationError) as e:
            logger.error(f"Unexpected response for title:{e}")
            raise AssertionError(e)

    @pytest.mark.parametrize(
        "params",
        [
            {"search": "MXD"},
            {"search": "44"},
            {"search": "2025-11-10"},
            {"search": "25MXD13"},
            {"search": "2025-03-03"},
            {"search": "2024-12-26"},
            {"search": 8},
            {"search": "2025-02-14"},
            {"search": "2025-03-03"},
            {"search": "2025-02-18"},
            {"order_by": "pool_name"},
            {"order_by": "pool_type"},
            {"order_by": "newsstand_week"},
            {"order_by": "presort_ready_date"},
            {"pool_name": "25THU03"},
            {"pool_type": "FLEX"},
            {"newsstand_week": 3},
            {"pool_start__range": "2025-02-2,2025-02-10"},
            {"start_in_home_date__range": "2025-03-22,2025-05-9"},
        ],
    )
    @pytest.mark.test_case_id("15286")
    def test_get_pool_weeks_with_params(
        self, api_client: APIClient, params: dict | None
    ):
        endpoint = "pool-weeks/"
        response = api_client.get(endpoint, params=params)

        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

        try:
            pool = PoolWeeksResponse(**response.json())
            assert pool.results != []
        except (AssertionError, ValidationError) as e:
            logger.error(f"Unexpected response for title:{e}")
            raise AssertionError(e)

        errors = validate_json_response_with_params(
            PoolWeeksResponse(**response.json()).results, params
        )
        assert errors == [], logger.info(f"Get titles/ failed with params {params}")
