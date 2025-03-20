import copy
import logging
import random

import pytest
from faker import Faker

from tests.titles_tests.helpers import title_data_factory
from utils.api_client import APIClient
from utils.api_models.titles_models import Title, CreateTitleResponse, StatusEnum


logger = logging.getLogger(__name__)


title_data = title_data_factory()


@pytest.fixture()
def title(api_client: APIClient, titles: Title) -> Title:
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
def draft_title(api_client: APIClient, titles: Title) -> CreateTitleResponse:
    faker = Faker()
    data = {field: None for field in CreateTitleResponse.__fields__}
    data["title"] = faker.word()
    data["accessed_by"] = titles[0].accessed_by.id
    data["status"] = StatusEnum.DRAFT.value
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
