import copy
import logging
import time
import uuid
from logging import config, getLogger
import datetime
from typing import TypeVar, Type
import pytest
import requests
import os
import yaml
from faker import Faker
from pydantic import BaseModel
from requests import RequestException

from tests.reservations_tests.conftest import reservation_data
from tests.titles_tests.helpers import (
    title_data_factory,
    extract_ids_from_nested_fields,
)
from utils.api_models.pool_weeks_models import PoolWeek, PoolWeeksResponse
from utils.api_models.reservations_models import (
    Reservation,
    ReservationShort,
    ReservationResponse,
)
from utils.api_models.titles_models import (
    Title,
    TitlesResponse,
    StatusEnum,
    CreateTitleResponse,
)

from utils.api_client import APIClient


T = TypeVar("T", bound=BaseModel)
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
        response = requests.post(location, data=payload, headers=headers, verify=False)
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
    return APIClient(
        base_url=configuration["api"]["co_mail_url"], token=auth_token_user
    )


@pytest.fixture
def api_client_user_non_enru(
    configuration: dict, auth_token_user_non_enru: str
) -> APIClient:
    return APIClient(
        base_url=configuration["api"]["co_mail_url"], token=auth_token_user_non_enru
    )


@pytest.fixture
def admin_api_client(configuration: dict, auth_token_admin: str) -> APIClient:
    return APIClient(
        base_url=configuration["api"]["co_mail_url"], token=auth_token_admin
    )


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
    customers_response = api_client.get(endpoint="tenants/customers/")
    customers_response.raise_for_status()
    data["customer"] = customers_response.json()[1]["id"]

    response = api_client.post(endpoint="titles/", json=data)
    try:
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        logger.error(f"Failed to create title: {e}\nResponse: {response.text}")
        raise
    created_id = response.json().get("id")
    logger.info(f"Created title id: {created_id}")
    title_obj = CreateTitleResponse(**response.json())
    try:
        yield title_obj
    finally:
        try:
            delete_response = api_client.delete(endpoint=f"titles/{created_id}/")
            delete_response.raise_for_status()
            logger.info(f"Removed title id: {created_id}")
        except Exception as e:
            logger.error(
                f"Failed to delete title id {created_id}: {e}\nResponse: {getattr(delete_response, 'text', 'no response')}"
            )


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
        api_client.delete(endpoint=f"reservations/{response.json()['id']}/")
        response.raise_for_status()
        logger.info(f"Removed reservation id: {response.json()['id']}")


def pytest_runtest_logstart(nodeid, location):
    logger.info(f" Starting test: {nodeid}")


@pytest.fixture(scope="session", autouse=True)
def setup(auth_token_admin: str, configuration: dict):
    admin_api_client = APIClient(
        base_url=configuration["api"]["co_mail_url"], token=auth_token_admin
    )
    prepare_for_tests(admin_api_client)
    yield
    clean_after_tests(admin_api_client)


def prepare_for_tests(api_client: APIClient):
    global initial_pool_weeks, initial_titles
    initial_pool_weeks = get_all_items(api_client, PoolWeeksResponse, "pool-weeks/")
    initial_titles = get_all_items(api_client, TitlesResponse, "titles/")

    dict_ = {
        "pool-weeks/upload/from-file/": os.path.join("data", "pool_weeks.xlsx"),
        "titles/upload/from-file/": os.path.join(
            "data", "Customer_Data_Master_correct_mail_class.xlsx"
        ),
    }

    for endpoint, file in dict_.items():
        try:
            with open(file, "rb") as f:
                file = {"file_uploaded": f}
                response = api_client.post(endpoint, files=file)
                response.raise_for_status()
        except Exception as e:
            logger.error(e)


def clean_after_tests(api_client: APIClient):
    global after_tests_pool_weeks, after_tests_titles
    after_tests_pool_weeks = get_all_items(api_client, PoolWeeksResponse, "pool-weeks/")
    after_tests_titles = get_all_items(api_client, TitlesResponse, "titles/")

    restore_items(
        api_client,
        endpoint="pool-weeks/",
        initial=initial_pool_weeks,
        after=after_tests_pool_weeks,
    )
    restore_items(
        api_client, endpoint="titles/", initial=initial_titles, after=after_tests_titles
    )


def get_all_items(
    api_client: APIClient, response_model: Type[T], endpoint
) -> list[dict]:
    items_list = []
    next_page = endpoint
    page = 1
    while next_page:

        response = api_client.get(
            endpoint=endpoint, params={"page_size": 100, "page": page}
        )
        response.raise_for_status()
        try:
            items = response_model(**response.json())
        except Exception as e:
            logger.error(f"Unexpected exception:{e}")
            raise e
        filtered_results = [
            item.model_dump(exclude={"updated_date", "updated_by"})
            for item in items.results
        ]
        items_list.extend(filtered_results)
        next_page = items.next
        page += 1
    return items_list


def restore_items(
    api_client: APIClient,
    endpoint: str,
    initial: list[dict],
    after: list[dict],
) -> None:
    initial_map = {item["id"]: item for item in initial}
    after_map = {item["id"]: item for item in after}

    if endpoint == "reservations/":
        extract_ids_from_nested_fields(initial_map, ["title", "pool_week"])
        extract_ids_from_nested_fields(after_map, ["title", "pool_week"])

    to_delete = [item for id_, item in after_map.items() if id_ not in initial_map]
    to_add = [item for id_, item in initial_map.items() if id_ not in after_map]
    to_update = [
        item
        for id_, item in after_map.items()
        if id_ in initial_map and item != initial_map[id_]
    ]
    for item in [*to_add, *to_update]:
        del item["created_date"]
        del item["created_by"]
        if endpoint == "titles/":
            accessed_by = item["accessed_by"]["id"]
            item["accessed_by"] = accessed_by
            customer_name = item["customer"]["name"]
            res = api_client.get("tenants/customers/")
            res.raise_for_status()
            customers = res.json()
            item["customer"] = next(
                (
                    customer["id"]
                    for customer in customers
                    if customer.get("name") == customer_name
                ),
                None,
            )

    if to_add:
        for item in to_add:
            try:
                del item["id"]
                response = api_client.post(endpoint=endpoint, data=item)
                response.raise_for_status()
                logger.info(f"Created {endpoint} id: {response.json()['id']}")
            except Exception as e:
                logger.error(f"Failed to create in {endpoint}: {e}\nPayload: {item}")

    if to_update:
        for item in to_update:
            item_id = item["id"]
            try:
                response = api_client.patch(endpoint=f"{endpoint}{item_id}/", json=item)
                response.raise_for_status()
                logger.info(f"Updated {endpoint} id: {item_id}")
            except Exception as e:
                logger.error(
                    f"Failed to update {endpoint} id {item_id}: {e}\nPayload: {item}"
                )

    if to_delete:
        for item in to_delete:
            item_id = item["id"]
            try:
                response = api_client.delete(endpoint=f"{endpoint}{item_id}/")
                response.raise_for_status()
                logger.info(f"Deleted {endpoint} id: {item_id}")
            except Exception as e:
                logger.error(f"Failed to delete {endpoint} id {item_id}: {e}")
