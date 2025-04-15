import copy
import logging

import pytest

from tests.pool_weeks_tests.helpers import pool_week_data_factory
from utils.api_client import APIClient
from utils.api_models.pool_weeks_models import PoolWeek

logger = logging.getLogger(__name__)


@pytest.fixture()
def pool_week(api_client: APIClient) -> PoolWeek:
    pool_week_data = pool_week_data_factory()
    data = copy.deepcopy(pool_week_data)
    response = api_client.post(endpoint="pool-weeks/", data=data)
    response.raise_for_status()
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
