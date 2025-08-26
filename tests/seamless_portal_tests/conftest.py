import json
import os
import re
import shutil
from logging import getLogger

import pytest
import random

from utils.api_client import APIClient
from utils.api_models.seamless_portal_models.pool_weeks_models import PoolWeek

logger = getLogger(__name__)


@pytest.fixture
def api_client(configuration: dict, auth_token_admin: str) -> APIClient:
    return APIClient(
        base_url=configuration["api"]["seamless_url"], token=auth_token_admin
    )


@pytest.fixture()
def pool_weeks(api_client: APIClient) -> list[PoolWeek]:
    response = api_client.get("pool-weeks/", params={"all_records": "true"})
    response.raise_for_status()
    response_json = response.json()  # if response is bytes or str
    pool_weeks = [PoolWeek(**item) for item in response_json]
    return pool_weeks
