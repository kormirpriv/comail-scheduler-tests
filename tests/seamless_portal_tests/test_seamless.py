import logging

from pydantic import ValidationError

from utils.api_client import APIClient
from utils.api_models.seamless_portal_models.versions_models import (
    VersionsResponse,
    Version,
)
from utils.api_models.seamless_portal_models.pool_weeks_models import PoolWeek


logger = logging.getLogger(__name__)


class TestSeamless:

    def test_get_versions(self, api_client: APIClient):
        endpoint = "versions/"
        response = api_client.get(endpoint)

        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

        try:
            titles = VersionsResponse(**response.json())
            assert titles.results != []
        except (AssertionError, ValidationError) as e:
            logger.error(f"Unexpected response for version:{e}")
            raise AssertionError(e)

    def test_get_pool_weeks(self, api_client: APIClient):
        endpoint = "pool-weeks/"
        response = api_client.get(endpoint, params={"all_records": "true"})

        assert response.status_code == 200, f"Unexpected status code: {response.text}"
        try:
            [PoolWeek(**item) for item in response.json()]
            assert response != [], f"Pool weeks can't be empty"
        except (AssertionError, ValidationError) as e:
            logger.error(f"Unexpected response for version:{e}")
            raise AssertionError(e)

