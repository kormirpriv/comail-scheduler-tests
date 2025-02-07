import copy
import csv
import logging
import os
from io import StringIO, BytesIO
import random

import pandas as pd

import pytest
from pydantic import ValidationError

from tests.reservations_tests.helper import (
    validate_json_response_with_params,
    reservation_data_factory,
    export_file_column_names,
)
from utils.api_client import APIClient
from utils.api_models.pool_weeks_models import PoolWeek, PoolWeeksResponse
from utils.api_models.reservations_models import (
    ReservationResponse,
    Reservation,
    ReservationShort,
    ReservationStatus,
    ReservationFile,
)
from utils.api_models.titles_models import Title, TitlesResponse

logger = logging.getLogger(__name__)

reservation_data = reservation_data_factory()


@pytest.fixture()
def reservation(
    api_client: APIClient, pool_weeks: list[PoolWeek], titles: list[Title]
) -> Reservation:
    data = copy.deepcopy(reservation_data)
    data["title"] = titles[0].id
    data["pool_week"] = pool_weeks[0].id
    response = api_client.post(endpoint="reservations/", json=data)
    response.raise_for_status()
    logger.info(f"Created reservation id: {response.json()['id']}")
    try:
        reservation = ReservationShort(**response.json())
        yield reservation
    except Exception as e:
        logger.error(e)
    finally:
        api_client.delete(endpoint=f"reservations/{response.json()['id']}")
        response.raise_for_status()
        logger.info(f"Removed reservation id: {response.json()['id']}")


@pytest.fixture()
def reservation_list(api_client: APIClient) -> list[Reservation]:
    response = api_client.get(endpoint="reservations/")
    response.raise_for_status()
    reservations = ReservationResponse(**response.json()).results
    return reservations


class TestReservations:
    @pytest.mark.test_case_id("15299")
    def test_create_reservation(
        self, reservation: Reservation, titles: list[Title], pool_weeks: list[PoolWeek]
    ):
        assert (
            reservation.title == titles[0].id
        ), "Unexpected title id used in newly created reservation"
        assert (
            reservation.pool_week == pool_weeks[0].id
        ), "Unexpected pool_week id used in newly created reservation"
        assert reservation.status == ReservationStatus.PENDING
        for k, v in reservation_data.items():
            if k not in ["status", "title", "pool_week"]:
                assert getattr(reservation, k) == v, f"Unexpected value for key:{k}"

    @pytest.mark.test_case_id("15300")
    @pytest.mark.parametrize(
        "field",
        [
            "event_name",
            "version",
            "quantity",
            "thickness",
            "height",
            "width",
            "weight",
            "title",
            "pool_week",
        ],
    )
    def test_create_reservation_without_required_fields(
        self, api_client: APIClient, field: str, titles: [Title], pool_weeks: [PoolWeek]
    ):
        data = copy.deepcopy(reservation_data)
        data["title"] = titles[0].id
        data["pool_week"] = pool_weeks[0].id
        del data[field]

        response = api_client.post(endpoint="reservations/", json=data)
        if response.status_code in [200, 201]:
            api_client.delete(endpoint=f"reservation/{response.json()['id']}")
            logger.warning(f"Removed reservation id: {response.json()['id']}")
        assert (
            response.status_code == 400
        ), f"Unexpected response status code: {response.text}"

    @pytest.mark.test_case_id("15292")
    def test_get_reservation_list(self, api_client: APIClient):
        response = api_client.get(endpoint="reservations/")
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"
        try:
            ReservationResponse(**response.json())
        except ValidationError as e:
            raise AssertionError(e)

    @pytest.mark.parametrize(
        "params",
        [
            {"search": "CANCELED"},
            {"order_by": "title__customer__name"},
            {"order_by": "pool_week__pool_start"},
            {"order_by": "pool_week__presort_ready_date"},
            {"order_by": "title__title"},
            {"status": ReservationStatus.PENDING},
            {"page": 2},
            {"page_size": 30},
            {"search": "25MXD"},
            {"search": "25MXD04", "order_by": "title__customer__name"},
            {"search": "25MXD04", "order_by": "title__customer__name", "page_size": 12},
        ],
    )
    @pytest.mark.test_case_id("15293")
    def test_get_reservation_with_params(
        self, api_client: APIClient, params: dict | None
    ):
        endpoint = "reservations/"
        response = api_client.get(endpoint, params=params)

        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"
        try:
            reservations = ReservationResponse(**response.json())
            assert reservations.results != []
        except ValidationError as e:
            logger.error(f"Unexpected response for title:{e}")
            raise AssertionError(e)
        errors = validate_json_response_with_params(
            ReservationResponse(**response.json()).results, params
        )
        assert errors == [], logger.info(f"Get titles/ failed with params {params}")

    @pytest.mark.parametrize(
        "status",
        [
            ReservationStatus.PENDING,
            ReservationStatus.APPROVED,
            ReservationStatus.CANCELED,
            ReservationStatus.COMPLETED,
        ],
    )
    @pytest.mark.test_case_id("15294")
    def test_get_reservation_filtered_by_status(
        self, api_client: APIClient, status: str
    ):
        endpoint = "reservations/"
        response = api_client.get(endpoint, params={"status": status})

        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"
        if response.json().get("results"):
            try:
                titles = ReservationResponse(**response.json())
                assert titles.results != []
            except (AssertionError, ValidationError) as e:
                logger.error(f"Unexpected response for title:{e}")
                raise AssertionError(e)
            reservations_with_error = [
                reservation
                for reservation in response.json()["results"]
                if reservation["status"] != status
            ]
            assert (
                not reservations_with_error
            ), f"Response contains reservations with unexpected status: {reservations_with_error}"

    @pytest.mark.test_case_id("15298")
    def test_export_reservations_to_csv(self, api_client: APIClient):
        response = api_client.get("reservations/export/")

        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}, text: {response.text}"
        assert (
            response.headers["Content-Type"] == "text/csv"
        ), f"Unexpected content type: {response.headers['Content-Type']}"
        response_data = csv.reader(StringIO(response.text))
        response_data_column_names = list(response_data)[0]

        assert (
            export_file_column_names == response_data_column_names
        ), f"Column names do not match: {response_data_column_names}"
        assert response_data.line_num > 1, f"File is empty."

    @pytest.mark.test_case_id("15612")
    def test_export_reservations_to_xlsx(self, api_client: APIClient):
        response = api_client.get(
            "reservations/export/", params={"output_format": "xlsx"}
        )
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"
        assert (
            response.headers["Content-Type"]
            == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        ), f"Unexpected content type: {response.headers['Content-Type']}"

        df = pd.read_excel(BytesIO(response.content))
        assert (
            list(df.columns) == export_file_column_names
        ), f"Unexpected columns: {df.columns}"
        assert len(df) > 1, f"File is empty."

    @pytest.mark.test_case_id("15613")
    def test_get_reservations_files(self, api_client: APIClient):
        response = api_client.get("reservations/files/")
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

        try:
            reservations = [ReservationFile(**item) for item in response.json()]
        except ValidationError as e:
            logger.error(f"Unexpected response for reservations:{e}")
            raise AssertionError(e)

    @pytest.mark.test_case_id("15614")
    def test_get_reservation_by_id(
        self, api_client: APIClient, reservation_list: list[Reservation]
    ):
        endpoint = "reservations/"
        reservation_ = random.choice(reservation_list)
        response = api_client.get(f"{endpoint}/{reservation_.id}")
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}. Should be 200."
        try:
            fetched_reservation = Reservation(**response.json())
        except (AssertionError, ValidationError) as e:
            logger.error(f"Unexpected response for get 'reservations/id':{e}")
            raise AssertionError(e)
        assert (
            reservation_ == fetched_reservation
        ), f"The fetched reservation is different from the expected one."

    @pytest.mark.test_case_id("15615")
    def test_get_reservation_non_existing_id(self, api_client: APIClient):
        non_existing_id = random.randint(10**9, 10**10 - 1)
        endpoint = f"reservations/{non_existing_id}"
        response = api_client.get(endpoint)
        assert (
            response.status_code == 404
        ), f"Unexpected status code: {response.status_code}"

    @pytest.mark.test_case_id("15616")
    def test_get_reservation_invalid_id(self, api_client: APIClient):
        invalid_id = "invalid_id"
        endpoint = f"reservation/{invalid_id}"
        response = api_client.get(endpoint)
        assert (
            response.status_code == 404
        ), f"Unexpected status code: {response.status_code}"

    @pytest.mark.test_case_id("15302")
    def test_create_reservation_invalid_title(
        self, api_client: APIClient, pool_weeks: list[PoolWeek], titles: list[Title]
    ):
        titles_ids = {title.id for title in titles}
        while (random_title_id := random.randint(1000, 99999999)) in titles_ids:
            logger.info("Regenerating new random title id.")

        data = copy.deepcopy(reservation_data)
        data["title"] = random_title_id
        data["pool_week"] = pool_weeks[0].id
        response = api_client.post(endpoint="reservations/", json=data)
        assert (
            response.status_code == 400
        ), f"Unexpected status code: {response.status_code}, text: {response.text}"

    @pytest.mark.test_case_id("15301")
    def test_create_reservation_invalid_pool_week(
        self, api_client: APIClient, pool_weeks: list[PoolWeek], titles: list[Title]
    ):
        pool_weeks_ids = {pool_week.id for pool_week in pool_weeks}
        while (random_pool_week_id := random.randint(1000, 99999999)) in pool_weeks_ids:
            logger.info("Regenerating new random pool week id.")

        data = copy.deepcopy(reservation_data)
        data["title"] = titles[0].id
        data["pool_week"] = random_pool_week_id
        response = api_client.post(endpoint="reservations/", json=data)
        assert (
            response.status_code == 400
        ), f"Unexpected status code: {response.status_code}, text: {response.text}"

    @pytest.mark.test_case_id("15306")
    def test_cancel_pending_reservation_by_user(
        self,
        api_client: APIClient,
        reservation_list: list[Reservation],
        reservation: Reservation,
    ):

        response = api_client.patch(
            endpoint=f"reservations/{reservation.id}/",
            data={"status": ReservationStatus.CANCELED.value},
        )

        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}, text: {response.text}"

        assert (
            response.json()["status"] == ReservationStatus.CANCELED.value
        ), f"Status is {response.json()['status']} instead of {ReservationStatus.CANCELED.value}"
        response = api_client.get(f"reservations/{reservation.id}")
        assert (
            response.json()["status"] == ReservationStatus.CANCELED.value
        ), f"Status is {response.json()['status']} instead of {ReservationStatus.CANCELED.value}"

    @pytest.mark.parametrize(
        "initial_status",
        [
            ReservationStatus.APPROVED.value,
            ReservationStatus.COMPLETED.value,
            ReservationStatus.CANCELED.value,
            ReservationStatus.NEW.value,
            ReservationStatus.PENDING.value,
        ],
    )
    @pytest.mark.test_case_id("15303")
    def test_change_reservation_status_by_user(
        self,
        api_client: APIClient,
        reservation: Reservation,
        initial_status: ReservationStatus,
        admin_api_client: APIClient,
    ):

        admin_api_client.patch(
            endpoint=f"reservations/{reservation.id}/",
            data={"status": initial_status},
        )

        for status in ReservationStatus:
            if (
                not (
                    initial_status == ReservationStatus.PENDING.value
                    and status == ReservationStatus.CANCELED.value
                )
                and (status != initial_status)
                and (status != ReservationStatus.CANCELED.value)
            ):
                reservation.status = status
                data = reservation.model_dump()
                response = api_client.put(
                    endpoint=f"reservations/{reservation.id}/",
                    data=data,
                )

                assert (
                    response.status_code == 200
                ), f"Unexpected status code: {response.status_code}, text: {response.text}"

                assert (
                    response.json()["status"] == initial_status
                ), f"Status is {response.json()['status']} instead of {initial_status}"

    @pytest.mark.parametrize(
        "on_status",
        [
            ReservationStatus.APPROVED.value,
            ReservationStatus.NEW.value,
            ReservationStatus.PENDING.value,
        ],
    )
    @pytest.mark.test_case_id("15305")
    def test_change_reservation_details_by_user(
        self,
        api_client: APIClient,
        admin_api_client: APIClient,
        reservation: Reservation,
        on_status: ReservationStatus,
    ):

        admin_api_client.patch(
            endpoint=f"reservations/{reservation.id}/",
            data={"status": on_status},
        )
        data = reservation_data_factory()
        data["title"] = reservation.title
        data["pool_week"] = reservation.pool_week

        response = api_client.put(endpoint=f"reservations/{reservation.id}/", data=data)

        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}, text: {response.text}"
        try:
            response_data = ReservationShort(**response.json())
        except ValidationError as e:
            logger.error(f"Unexpected response for get 'reservations/id':{e}")
            raise AssertionError(e)

        assert response_data.version == data.get(
            "version"
        ), f"Version {response_data.version} is different from the expected version: {data.get('version')}"
        assert response_data.poly == data.get(
            "poly"
        ), f"Poly {response_data.poly} is different from the expected poly: {data.get('poly')}"
        assert response_data.event_name == data.get(
            "event_name"
        ), f" Event name {response_data.event_name} is different from the expected event name: {data.get('event_name')}"
        assert response_data.client_job_identifier == data.get(
            "client_job_identifier"
        ), f" Client job identifier {response_data.client_job_identifier} is different from the expected client job identifier: {data.get('client_job_identifier')}"
        assert response_data.quantity == data.get(
            "quantity"
        ), f"Quantity {response_data.quantity} is different from the expected quantity: {data.get('quantity')}"
        assert response_data.thickness == data.get(
            "thickness"
        ), f"Thickness {response_data.thickness} is different from the expected thickness: {data.get('thickness')}"
        assert response_data.height == data.get(
            "height"
        ), f"Height {response_data.height} is different from the expected height: {data.get('height')}"
        assert response_data.width == data.get(
            "width"
        ), f"Width {response_data.width} is different from the expected width: {data.get('width')}"
        assert response_data.weight == data.get(
            "weight"
        ), f"Weight {response_data.weight} is different from the expected weight: {data.get('weight')}"
        assert response_data.client_account_manager == data.get(
            "client_account_manager"
        ), f" Client account manager {response_data.client_account_manager} is different from the expected client account manager: {data.get('client_account_manager')}"
