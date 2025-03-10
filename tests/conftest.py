import logging
from logging import config, getLogger
import pytest
import requests
import os
import yaml
from requests import RequestException
from utils.api_models.pool_weeks_models import PoolWeek, PoolWeeksResponse
from utils.api_models.titles_models import Title, TitlesResponse, StatusEnum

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
    location = configuration.get("token_auth").get("token_url")
    payload = {
        "username": configuration.get("token_auth").get("user_username"),
        "password": configuration.get("token_auth").get("user_password"),
        "grant_type": "password",
        "scope": configuration.get("token_auth").get("scope"),
        "client_id": configuration.get("token_auth").get("client_id"),
        "response_type": "token id_token",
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
        return token
    except RequestException as e:
        raise RequestException(e)
    except ValueError as e:
        raise ValueError(e)


def auth_token(configuration: dict, user: str, pswd: str) -> str:
    location = configuration.get("token_auth").get("token_url")
    payload = {
        "username": user,
        "password": pswd,
        "grant_type": "password",
        "scope": configuration.get("token_auth").get("scope"),
        "client_id": configuration.get("token_auth").get("client_id"),
        "response_type": "token id_token",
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
