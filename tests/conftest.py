import copy
import logging
import uuid
from logging import config, getLogger
import datetime

import pytest
import requests
import os
import yaml
from requests import RequestException

from tests.reservations_tests.conftest import reservation_data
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

with open(
    os.path.join(
        os.path.realpath(os.path.join(os.getcwd(), os.path.dirname(__file__))),
        "../logging.yml",
    ),
    "r",
) as f:
    config = yaml.safe_load(f.read())
    logging.config.dictConfig(config)


@pytest.fixture(scope="session")
def configuration() -> dict:
    with open(os.path.join("env", "config.yaml"), "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


@pytest.fixture(scope="session")
def auth_token_user(configuration: dict) -> str:
    return auth_token(
        configuration,
        user=configuration.get("token_auth").get("user_username"),
        pswd=configuration.get("token_auth").get("user_password"),
    )


@pytest.fixture(scope="session")
def auth_token_user_non_enru(configuration: dict) -> str:
    return auth_token(
        configuration,
        user=configuration.get("token_auth").get("user_non_enru_username"),
        pswd=configuration.get("token_auth").get("user_non_enru_password"),
    )


def auth_token(configuration: dict, user: str, pswd: str) -> str:
    location = configuration.get("token_auth").get("token_url")
    payload = {
        "username": user,
        "password": pswd,
        "grant_type": "password",
        "scope": configuration.get("token_auth").get("scope"),
        "client_id": configuration.get("token_auth").get("client_id"),
        "response_type": "token id_token",
        "nonce": uuid.uuid4(),
    }
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
    }

    try:
        response = requests.post(location, data=payload, headers=headers)
        response.raise_for_status()
        token = response.json().get("access_token")
        if not token:
            raise ValueError("Token not found in response")

        headers = {
            "authorization": f"Bearer {token}",
        }
        location = configuration.get("token_auth").get("user_manager_url")
        response = requests.post(location, headers=headers, verify=False)
        response.raise_for_status()
        return token
    except RequestException as e:
        raise RequestException(e)
    except ValueError as e:
        raise ValueError(e)


@pytest.fixture(scope="session")
def auth_token_admin(configuration: dict) -> str:
    return auth_token(
        configuration,
        user=configuration.get("token_auth").get("admin_username"),
        pswd=configuration.get("token_auth").get("admin_password"),
    )


@pytest.fixture
def api_client(configuration: dict, auth_token_user: str) -> APIClient:
    return APIClient(base_url=configuration["api"]["url"], token=auth_token_user)


@pytest.fixture
def api_client_user_non_enru(
    configuration: dict, auth_token_user_non_enru: str
) -> APIClient:
    return APIClient(
        base_url=configuration["api"]["url"], token=auth_token_user_non_enru
    )


@pytest.fixture
def admin_api_client(configuration: dict, auth_token_admin: str) -> APIClient:
    return APIClient(base_url=configuration["api"]["url"], token=auth_token_admin)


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
def titles_active(titles: list[Title]) -> list[Title]:
    titles = [t for t in titles if t.status == StatusEnum.ACTIVE]
    return titles


@pytest.fixture()
def title(api_client: APIClient, titles: Title) -> Title:
    title_data = title_data_factory()
    data = copy.deepcopy(title_data)
    data["accessed_by"] = titles[0].accessed_by.id
    customers = api_client.get(endpoint="tenants/customers/")
    data["customer"] = customers.json()[1]["id"]
    response = api_client.post(endpoint="titles/", json=data)
    response.raise_for_status()
    logger.info(f"Created title id: {response.json()['id']}")
    try:
        title = CreateTitleResponse(**response.json())
        yield title
    except Exception as e:
        logger.error(e)
    finally:
        api_client.delete(endpoint=f"titles/{response.json()['id']}/")
        response.raise_for_status()
        logger.info(f"Removed title id: {response.json()['id']}")


@pytest.fixture()
def reservation(
    api_client: APIClient, pool_weeks: list[PoolWeek], titles_active: list[Title]
) -> Reservation:
    data = copy.deepcopy(reservation_data)
    data["title"] = titles_active[0].id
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


def pytest_runtest_logstart(nodeid, location):
    logger.info(f" Starting test: {nodeid}")
