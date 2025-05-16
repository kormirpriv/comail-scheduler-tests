import copy
from logging import config, getLogger


import pytest
import requests

from tests.reservations_tests.helper import reservation_data_factory
from tests.titles_tests.helpers import title_data_factory
from utils.api_models.pool_weeks_models import PoolWeek, PoolWeeksResponse
from utils.api_models.reservations_models import Reservation, ReservationShort
from utils.api_models.titles_models import (
    Title,
    TitlesResponse,
    StatusEnum,
    CreateTitleResponse,
)

from utils.api_client import APIClient

logger = getLogger(__name__)


@pytest.fixture()
def pool_weeks_non_enru(api_client_user_non_enru: APIClient) -> list[PoolWeek]:
    response = api_client_user_non_enru.get(endpoint="pool-weeks/")
    response.raise_for_status()
    pool_weeks = PoolWeeksResponse(**response.json()).results
    return pool_weeks


@pytest.fixture()
def titles_non_enru(api_client_user_non_enru: APIClient) -> list[Title]:
    response = api_client_user_non_enru.get(endpoint="titles/")
    response.raise_for_status()
    titles = TitlesResponse(**response.json()).results
    return titles


@pytest.fixture()
def titles_active_non_enru(titles_non_enru: list[Title]) -> list[Title]:
    titles = [t for t in titles_non_enru if t.status == StatusEnum.ACTIVE]
    return titles


@pytest.fixture()
def title_non_enru(
    api_client_user_non_enru: APIClient, titles_non_enru: Title
) -> Title:
    title_data = title_data_factory()
    data = copy.deepcopy(title_data)
    data["accessed_by"] = titles_non_enru[0].accessed_by.id
    customers = api_client_user_non_enru.get(endpoint="tenants/customers/")
    data["customer"] = customers.json()[1]["id"]
    response = api_client_user_non_enru.post(endpoint="titles/", json=data)
    try:
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        logger.error(f"Failed to create title: {e}\nResponse: {response.text}")
        raise
    logger.info(f"Created title id: {response.json()['id']}")
    try:
        title = CreateTitleResponse(**response.json())
        yield title
    except Exception as e:
        logger.error(e)
    finally:
        api_client_user_non_enru.delete(endpoint=f"titles/{response.json()['id']}/")
        response.raise_for_status()
        logger.info(f"Removed title id: {response.json()['id']}")


@pytest.fixture()
def reservation_non_enru(
    api_client_user_non_enru: APIClient,
    pool_weeks_non_enru: list[PoolWeek],
    titles_active_non_enru: list[Title],
) -> Reservation:
    reservation_data = reservation_data_factory()
    data = copy.deepcopy(reservation_data)
    data["title"] = titles_active_non_enru[0].id
    data["pool_week"] = pool_weeks_non_enru[0].id
    response = api_client_user_non_enru.post(endpoint="reservations/", json=data)
    try:
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        logger.error(f"Failed to create reservation: {e}\nResponse: {response.text}")
        raise
    logger.info(f"Created reservation id: {response.json()['id']}")
    try:
        reservation = ReservationShort(**response.json())
        yield reservation
    except Exception as e:
        logger.error(e)
    finally:
        api_client_user_non_enru.delete(
            endpoint=f"reservations/{response.json()['id']}"
        )
        response.raise_for_status()
        logger.info(f"Removed reservation id: {response.json()['id']}")
