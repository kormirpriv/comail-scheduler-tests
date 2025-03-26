import logging
from io import BytesIO

import pandas as pd
import pytest
from utils.api_client import APIClient
from utils.api_models.activity_logs_models import (
    ActivityLogsResponse,
    Type,
    ActivityLogsCount,
    ActivityLogs,
)
from tests.activity_logs_tests.helper import validate_json_response_with_params


logger = logging.getLogger(__name__)

column_names = {
    "READ/UNREAD",
    "DATE/TIME",
    "ID",
    "TYPE",
    "ACTION",
    "DETAILS",
    "CLIENT NAME",
    "TITLE NAME",
    "POOL NAME",
    "CUSTOMER JOB #",
    "EVENT/ISSUE NAME",
    "ACTION BY",
}


class TestActivityLogs:

    @pytest.mark.test_case_id("16082")
    @pytest.mark.parametrize(
        "params",
        [
            {"search": "Title"},
            {"order_by": "client_name"},
            {"order_by": "title_name"},
            {"order_by": "created_date"},
            {"order_by": "action"},
            {"order_by": "type"},
            {"type": "Title"},
            {"type": "Reservation"},
            {"page_size": 30},
            {"is_read": False},
            {"is_read": True},
        ],
    )
    def test_get_activity_logs(self, api_client: APIClient, params):
        response = api_client.get(endpoint="activity-logs/", params=params)
        assert response.status_code == 200
        try:
            activity_logs = ActivityLogsResponse(**response.json())
        except ValueError as e:
            logger.error(f"Unexpected response for activity logs:{e}")
            raise AssertionError(e)
        assert activity_logs.results != []
        errors = validate_json_response_with_params(
            ActivityLogsResponse(**response.json()).results, params
        )
        assert errors == [], logger.info(f"Get titles/ failed with params {params}")

    @pytest.mark.parametrize(
        "params",
        [
            {"output_format": "pdf"},
            {"output_format": "csv"},
            {"output_format": "xlsx"},
        ],
    )
    @pytest.mark.test_case_id("16083")
    def test_export_activity_logs_by_user(self, api_client: APIClient, params):
        response = api_client.get(endpoint="activity-logs/export/", params=params)
        if params["output_format"] == "pdf":
            assert (
                response.status_code == 200
            ), f"Unexpected status code: {response.status_code}"
            assert (
                response.headers["Content-Type"] == "application/pdf"
            ), f"Unexpected content type: {response.headers['Content-Type']}"
        else:
            assert (
                response.status_code == 400
            ), f"Unexpected status code: {response.status_code}"

    @pytest.mark.parametrize(
        "params, content_type",
        [
            [{"output_format": "pdf"}, "application/pdf"],
            [{"output_format": "csv"}, "text/csv"],
            [
                {"output_format": "xlsx"},
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            ],
        ],
    )
    @pytest.mark.test_case_id("16091")
    def test_export_activity_logs_by_admin(
        self, admin_api_client: APIClient, params, content_type
    ):
        response = admin_api_client.get(endpoint="activity-logs/export/", params=params)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"
        assert (
            response.headers["Content-Type"] == content_type
        ), f"Unexpected content type: {response.headers['Content-Type']}"
        if params["output_format"] != "pdf":
            if params["output_format"] == "csv":
                df = pd.read_csv(BytesIO(response.content))
            elif params["output_format"] == "xlsx":
                df = pd.read_excel(BytesIO(response.content))

            assert not df.empty, "The file is empty!"

            actual_columns = set(df.columns)

            assert (
                not column_names - actual_columns
            ), f"Missing column: {column_names - actual_columns}"
            assert (
                not actual_columns - column_names
            ), f"Unexpected columns: {actual_columns - column_names}"

    @pytest.mark.test_case_id("16084")
    def test_get_unread_activity_logs_count(self, api_client: APIClient):
        response = api_client.get(endpoint="activity-logs/unread_logs_count/")
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"
        try:
            activity_logs_count = ActivityLogsCount(**response.json())
        except ValueError as e:
            logger.error(f"Unexpected response for activity logs count:{e}")
            raise AssertionError(e)

    @pytest.mark.test_case_id("16085")
    def test_mark_activity_logs_as_read(self, api_client: APIClient, title):
        response = api_client.get(endpoint="activity-logs/")
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"
        try:
            activity_logs = ActivityLogsResponse(**response.json())
        except ValueError as e:
            logger.error(f"Unexpected response for activity logs:{e}")
            raise AssertionError(e)

        log = [
            item
            for item in activity_logs.results
            if item.object_id == title.id and item.type == Type.Title.value
        ]

        response = api_client.post(endpoint=f"activity-logs/{log[0].id}/mark_as_read/")

        assert response.status_code == 200
        log_id = log[0].id
        response = api_client.get(endpoint="activity-logs/", params={"is_read": "true"})
        try:
            activity_logs = ActivityLogsResponse(**response.json())
        except ValueError as e:
            logger.error(f"Unexpected response for activity logs:{e}")
            raise AssertionError(e)
        log = [item for item in activity_logs.results if item.id == log_id]
        assert log[0].is_read == True

    @pytest.mark.test_case_id("16085")
    def test_mark_activity_logs_as_unread(self, api_client: APIClient, title):
        response = api_client.get(endpoint="activity-logs/")
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"
        try:
            activity_logs = ActivityLogsResponse(**response.json())
        except ValueError as e:
            logger.error(f"Unexpected response for activity logs:{e}")
            raise AssertionError(e)

        log = [
            item
            for item in activity_logs.results
            if item.object_id == title.id and item.type == Type.Title.value
        ]

        api_client.post(endpoint=f"activity-logs/{log[0].id}/mark_as_read/")
        api_client.post(endpoint=f"activity-logs/{log[0].id}/mark_as_unread/")

        log_id = log[0].id
        response = api_client.get(
            endpoint="activity-logs/", params={"is_read": "false"}
        )
        try:
            activity_logs = ActivityLogsResponse(**response.json())
        except ValueError as e:
            logger.error(f"Unexpected response for activity logs:{e}")
            raise AssertionError(e)
        log = [item for item in activity_logs.results if item.id == log_id]
        assert log[0].is_read == False
