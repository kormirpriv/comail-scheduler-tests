import copy
import logging

import pytest
import requests
from tests.conftest import get_all_items
from tests.pool_weeks_tests.helpers import pool_week_data_factory
from utils.api_client import APIClient
from utils.api_models.pool_weeks_models import PoolWeek, PoolWeeksResponse

logger = logging.getLogger(__name__)


@pytest.fixture()
def pool_week(api_client: APIClient) -> PoolWeek:
    data = pool_week_data_factory()
    response = api_client.post(endpoint="pool-weeks/", data=data)
    try:
        response.raise_for_status()
    except requests.exceptions.HTTPError as e:
        logger.error(f"Failed to create title: {e}\nResponse: {response.text}")
        raise
    logger.info(f"Created pool week id: {response.json()['id']}")
    try:
        pool = PoolWeek(**response.json())
        yield pool
    except AssertionError as e:
        logger.error(f"Unexpected response for title:{e}")
    finally:
        api_client.delete(endpoint=f'pool-weeks/{response.json()["id"]}/')
        response.raise_for_status()
        logger.info(f"Removed pool week with id: {response.json()['id']}")
