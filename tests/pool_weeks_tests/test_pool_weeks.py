import logging
import random
from io import BytesIO
from zipfile import ZipFile

import pandas as pd
import pytest
import os
from pydantic import ValidationError
from utils.api_client import APIClient
from utils.api_models.pool_weeks_models import PoolWeeksResponse, PoolWeek
from tests.pool_weeks_tests.helpers import (
    validate_json_response_with_params,
    pool_week_data_factory,
)
from tests.helpers import validate_pagination

logger = logging.getLogger(__name__)

export_file_headers = {
    "Pool Name",
    "Pool Type",
    "File Due Date",
    "Print Product Due Date",
    "Pool Start Date",
    "In Home Start Date",
}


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
            assert pool.results != [], "Empty pool weeks"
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
            {"pool_start__month": 4},
            {"start_in_home_date__month": 5},
            {"pool_start__year": 2025},
            {"start_in_home_date__year": 2025},
            {"page_size": 30},
            {
                "pool_start__range": "2025-02-2,2025-02-10",
                "order_by": "newsstand_week",
                "search": "MXD",
            },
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

    @pytest.mark.test_case_id("15287")
    def test_pool_weeks_pagination(self, api_client: APIClient):
        errors = validate_pagination(
            api_client, endpoint="pool-weeks/", response_model=PoolWeeksResponse
        )
        assert not errors, f"Errors encountered in pagination: {errors}"

    @pytest.mark.test_case_id("15557")
    def test_get_pool_weeks_notfound_search(self, api_client: APIClient):
        params = {"search": f"{'abcdefghij' * 10}"}
        endpoint = "pool-weeks/"
        response = api_client.get(endpoint, params=params)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}. Should be 200."
        assert response.json()["results"] == [], "Results are not empty"

    @pytest.mark.test_case_id("15558")
    def test_get_pool_weeks_long_search(self, api_client: APIClient):
        params = {"search": f"{'abcdefghij' * 1000}"}
        endpoint = "pool_weeks/"
        response = api_client.get(endpoint, params=params)
        assert (
            response.status_code == 414
        ), f"Unexpected status code: {response.status_code}. Should be 431."

    @pytest.mark.test_case_id("15559")
    def test_get_pool_week_by_id(
        self, api_client: APIClient, pool_weeks: list[PoolWeek]
    ):
        endpoint = "pool-weeks/"
        pool_week = random.choice(pool_weeks)
        response = api_client.get(f"{endpoint}/{pool_week.id}/")
        print(response.url)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}. Should be 200."
        try:
            fetched_pool_week = PoolWeek(**response.json())
        except (AssertionError, ValidationError) as e:
            logger.error(f"Unexpected response for get 'pool-weeks/id':{e}")
            raise AssertionError(e)
        assert (
            pool_week == fetched_pool_week
        ), "The fetched pool week is different from the expected one."

    @pytest.mark.test_case_id("15560")
    def test_get_pool_week_non_existing_id(self, api_client: APIClient):
        non_existing_id = random.randint(10**9, 10**10 - 1)
        endpoint = f"pool-weeks/{non_existing_id}"
        response = api_client.get(endpoint)
        assert (
            response.status_code == 404
        ), f"Unexpected status code: {response.status_code}"

    @pytest.mark.test_case_id("15561")
    def test_get_pool_weeks_invalid_id(self, api_client: APIClient):
        invalid_id = "invalid_id"
        endpoint = f"pool-weeks/{invalid_id}"
        response = api_client.get(endpoint)
        assert (
            response.status_code == 404
        ), f"Unexpected status code: {response.status_code}"

    @pytest.mark.parametrize(
        "params, content_type",
        [
            [{"output_format": "csv"}, "application/zip"],
            [
                {"output_format": "xlsx"},
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            ],
            [{"output_format": "pdf"}, "application/zip"],
        ],
    )
    def test_export_pool_weeks_admin(
        self, admin_api_client: APIClient, params, content_type
    ):
        endpoint = "pool-weeks/export/"
        response = admin_api_client.get(endpoint, params=params)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"
        assert (
            response.headers["Content-Type"] == content_type
        ), f"Unexpected content type: {response.headers['Content-Type']}"

        if params["output_format"] != "pdf":
            if params["output_format"] == "csv":
                zip_bytes = BytesIO(response.content)
                with ZipFile(zip_bytes, "r") as zip_ref:
                    assert (
                        len(zip_ref.namelist()) == 3
                    ), f"Incorrect number of the return files {len(zip_ref.namelist())}, should be 3. "
                    file_names = zip_ref.namelist()
                    for file_name in file_names:
                        with zip_ref.open(file_name) as file:
                            df = pd.read_csv(file)
                            assert not df.empty, "The file is empty!"
                            actual_columns = set(df.columns)

                            assert (
                                not export_file_headers - actual_columns
                            ), f"Missing column: {export_file_headers - actual_columns}"
                            assert (
                                not actual_columns - export_file_headers
                            ), f"Unexpected columns: {actual_columns - export_file_headers}"

            elif params["output_format"] == "xlsx":
                df = pd.read_excel(BytesIO(response.content))

                assert not df.empty, "The file is empty!"

            actual_columns = set(df.columns)

            assert (
                not export_file_headers - actual_columns
            ), f"Missing column: {export_file_headers - actual_columns}"
            assert (
                not actual_columns - export_file_headers
            ), f"Unexpected columns: {actual_columns - export_file_headers}"

    @pytest.mark.parametrize(
        "params",
        [
            {"output_format": "csv"},
            {"output_format": "xlsx"},
            {"output_format": "pdf"},
        ],
    )
    def test_export_pool_weeks_user(self, api_client: APIClient, params):
        endpoint = "pool-weeks/export/"
        response = api_client.get(endpoint, params=params)

        if params["output_format"] == "pdf":
            assert (
                response.status_code == 200
            ), f"Unexpected status code: {response.status_code}"
            assert (
                response.headers["Content-Type"] == "application/zip"
            ), f"Unexpected content type: {response.headers['Content-Type']}"
        elif params["output_format"] == "csv" or params["output_format"] == "xlsx":
            assert (
                response.status_code == 400
            ), f"Unexpected status code: {response.status_code}"
            assert (
                response.headers["Content-Type"] == "application/json"
            ), f"Unexpected content type: {response.headers['Content-Type']}"

    def test_add_pool_week(self, api_client: APIClient, pool_week: PoolWeek):
        response = api_client.get(f"pool-weeks/{pool_week.id}/")
        assert response.status_code == 200
        try:
            retrieved_pool = PoolWeek(**response.json())
        except ValidationError as e:
            raise AssertionError(e)
        assert (
            retrieved_pool == pool_week
        ), "The pool week is different from the expected one."

    def test_put_pool_week(self, api_client: APIClient, pool_week: PoolWeek):
        data = pool_week_data_factory()
        print(data["group"])
        data["group"] = pool_week.group
        data["pool_start"] = pool_week.pool_start
        response = api_client.put(endpoint=f"/pool-weeks/{pool_week.id}/", data=data)
        assert response.status_code == 200
        try:
            retrieved_pool = PoolWeek(**response.json())
        except ValidationError as e:
            raise AssertionError(e)
        filtered_pool_week_response = retrieved_pool.dict(
            exclude={
                "id",
                "is_new_pool_type",
                "presort_ready_date_formatted",
                "product_due_formatted",
                "pool_start_formatted",
                "start_in_home_date_formatted",
                "created_date",
                "updated_date",
            }
        )
        assert (
            filtered_pool_week_response == data
        ), "The pool week is different from the expected one."

    def test_patch_pool_week(self, api_client: APIClient, pool_week: PoolWeek):
        data = {"pool_type": "POL"}
        response = api_client.patch(endpoint=f"/pool-weeks/{pool_week.id}/", data=data)
        assert response.status_code == 200
        try:
            retrieved_pool = PoolWeek(**response.json())
        except ValidationError as e:
            raise AssertionError(e)
        assert (
            retrieved_pool.pool_type == data["pool_type"]
        ), "The pool week is different from the expected one."
