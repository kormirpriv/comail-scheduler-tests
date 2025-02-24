import logging
import mimetypes
import os
from io import BytesIO

import pytest
from pydantic import ValidationError

from utils.api_client import APIClient
from utils.api_models.reservations_models import (
    ReservationFile,
)
from utils.api_models.titles_models import Title
from utils.api_models.reservations_models import Reservation

logger = logging.getLogger(__name__)


class TestReservationFiles:
    @pytest.mark.test_case_id("15613")
    def test_get_all_reservations_files(
        self, api_client: APIClient, reservation_file: ReservationFile
    ):
        response = api_client.get("reservations/files/")
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

        try:
            reservation_files = [ReservationFile(**item) for item in response.json()]
            assert (
                reservation_file in reservation_files
            ), f"Could not find reservation file {reservation_file}"
        except ValidationError as e:
            logger.error(f"Unexpected response for reservations:{e}")
            raise AssertionError(e)

    @pytest.mark.test_case_id("15704")
    def test_get_reservations_files(
        self,
        api_client: APIClient,
        reservation_file: ReservationFile,
    ):
        response = api_client.get(f"reservations/{reservation_file.reservation}/files/")
        assert response.status_code == 200
        try:
            files = [ReservationFile(**item) for item in response.json()]
            assert (
                reservation_file in files
            ), f"Could not find reservation file {reservation_file}"
        except ValidationError as e:
            logger.error(f"Unexpected response for reservations:{e}")
            raise AssertionError(e)

    @pytest.mark.parametrize(
        "type",
        [
            "COVER",
            "ATTACHMENT",
        ],
    )
    @pytest.mark.test_case_id("15309")
    def test_post_reservation_files(
        self, api_client: APIClient, reservation: Reservation, type: str
    ):
        filepath = os.path.join("data", "Roles.pdf")
        mime_type = mimetypes.guess_type(filepath)[0]
        with open(filepath, "rb") as f:
            data = {
                "reservation": reservation.id,
                "type": type,
            }
            files = {"file": (filepath, f, mime_type)}
            response = api_client.post(
                endpoint=f"reservations/files/upload/", files=files, data=data
            )

        assert (
            response.status_code == 201
        ), f"Unexpected status code: {response.status_code}"
