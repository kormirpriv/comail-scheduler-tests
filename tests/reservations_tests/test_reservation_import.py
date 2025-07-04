import logging
import os
from io import StringIO, BytesIO

import pandas as pd

import pytest
from pydantic import ValidationError

from tests.reservations_tests.helper import (
    export_file_column_names,
    validate_json_import_files_response_with_params,
)
from utils.api_client import APIClient
from utils.api_models.reservation_import_models import (
    ReservationImport,
    ReservationImportResponse,
)

logger = logging.getLogger(__name__)


class TestImportFiles:
    @pytest.mark.test_case_id("16746")
    def test_get_reservation_import_files(
        self, admin_api_client: APIClient, reservation_import_file: ReservationImport
    ):
        response = admin_api_client.get("reservations/import-files/")
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code} for endpoint reservations/import-files/, {response.text}."

        try:
            ReservationImportResponse(**response.json())
        except ValidationError as e:
            raise AssertionError(e)

    @pytest.mark.parametrize(
        "params",
        [
            {"order_by": "approved_date"},
            {"order_by": "approved_by"},
            {"order_by": "created_date"},
            {"order_by": "created_by"},
            {"order_by": "number_of_reservations"},
            {"order_by": "filename"},
            {"page_size": 10},
        ],
    )
    @pytest.mark.test_case_id("16747")
    def test_get_reservation_import_files_with_params(
        self,
        admin_api_client: APIClient,
        reservation_import_file: ReservationImport,
        params: dict | None,
    ):
        response = admin_api_client.get("reservations/import-files/", params=params)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code} for endpoint reservations/import-files/, {response.text}."

        try:
            reservation_imports = ReservationImportResponse(**response.json())
        except ValidationError as e:
            raise AssertionError(e)
        errors = validate_json_import_files_response_with_params(
            reservation_imports.results, params
        )
        assert errors == [], logger.info(
            f"Get reservations/import-files/ failed with params {params}, errors: {errors}"
        )

    @pytest.mark.test_case_id("16748")
    def test_reject_reservations(self, admin_api_client: APIClient):
        filepath = os.path.join("data", "reservation_data.xlsx")

        with open(filepath, "rb") as f:
            file = {"file_uploaded": f}
            response = admin_api_client.post(
                "reservations/upload/from-file/", files=file
            )
        reservation_import: ReservationImport = None
        response = admin_api_client.get(
            "reservations/import-files/", params={"order_by": "-created_date"}
        )

        try:

            import_file = ReservationImportResponse(**response.json())
            reservation_import = import_file.results[0]
            logger.info(reservation_import)
        except Exception as e:
            logger.error(e)

        response = admin_api_client.post(
            f"reservations/import-files/{reservation_import.id}/reject/"
        )
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code} for endpoint: /reservations/import-files/{reservation_import.id}/reject/, {response.text}."

        response = admin_api_client.get(
            "reservations/import-files/",
            params={"order_by": "-created_date", "page_size": 50},
        )
        try:
            import_files = ReservationImportResponse(**response.json())
        except ValidationError as e:
            raise AssertionError(e)

        assert not any(
            item.id == reservation_import.id for item in import_files.results
        ), f"Import file with pk {import_files.id} is not rejected."

    @pytest.mark.test_case_id("16749")
    def test_export_reservation_import_file(
        self, admin_api_client: APIClient, reservation_import_file: ReservationImport
    ):
        import_file_id = reservation_import_file.id
        response = admin_api_client.get(
            f"reservations/import-files/{import_file_id}/export/",
            params={"output_format": "xlsx"},
        )
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code} for endpoint: /reservations/import-files/{import_file_id}/export/, {response.text}."
        assert (
            response.headers["Content-Type"]
            == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        ), f"Unexpected content type: {response.headers['Content-Type']}"

        df = pd.read_excel(BytesIO(response.content))

        assert (
            list(df.columns) == export_file_column_names
        ), f"Unexpected columns: {df.columns}"

        assert len(df) >= 1, f"File has no data rows."
