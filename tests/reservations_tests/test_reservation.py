import copy
import logging

import pytest
from pydantic import ValidationError

from tests.reservations_tests.helper import (
    validate_json_response_with_params,
    reservation_data_factory,
)
from utils.api_client import APIClient
from utils.api_models.pool_weeks_models import PoolWeek, PoolWeeksResponse
from utils.api_models.reservations_models import (
    ReservationResponse,
    Reservation,
    ReservationShort,
    ReservationStatus,
)
from utils.api_models.titles_models import Title, TitlesResponse

logger = logging.getLogger(__name__)

reservation_data = reservation_data_factory()


@pytest.fixture()
def pool_weeks(api_client: APIClient) -> list[PoolWeek]:
    response = api_client.get(endpoint="pool-weeks/")
    response.raise_for_status()
    pool_weeks = PoolWeeksResponse(**response.json()).results
    return pool_weeks


@pytest.fixture()
def titles(api_client: APIClient) -> list[Title]:
    response = api_client.get(endpoint="titles/")
    response.raise_for_status()
    titles = TitlesResponse(**response.json()).results
    return titles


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
        assert response.status_code == 400, f"Unexpected response status code: {response.text}"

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
