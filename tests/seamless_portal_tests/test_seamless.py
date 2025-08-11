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

    def test_get_versions(self, api_client: APIClient, versions: list[Version]):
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

    def test_get_pool_weeks(self, api_client: APIClient, new_pool_week: PoolWeek):
        endpoint = "pool-weeks/"
        response = api_client.get(endpoint, params={"all_records": "true"})

        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.text}"
        try:
            [PoolWeek(**item) for item in response.json()]
            assert response != []
        except (AssertionError, ValidationError) as e:
            logger.error(f"Unexpected response for version:{e}")
            raise AssertionError(e)

    def test_get_pool_week_by_id(self, api_client: APIClient, new_pool_week: PoolWeek):
        endpoint = f"pool-weeks/{new_pool_week.id}/"
        response = api_client.get(endpoint)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"
        try:
            pool_week = PoolWeek(**response.json())
            errors = []
            checks = [
                ("id", new_pool_week.id),
                ("week", new_pool_week.week),
                ("year", new_pool_week.year),
                ("versions_files", new_pool_week.versions_files),
                ("pool_week_status", new_pool_week.pool_week_status),
            ]

            for attr, expected in checks:
                actual = getattr(pool_week, attr)
                if actual != expected:
                    errors.append(f"Unexpected pool week {attr}: {actual} (expected: {expected})")

            if errors:
                raise AssertionError(" | ".join(errors))
        except (AssertionError, ValidationError) as e:
            logger.error(f"Unexpected response for version:{e}")
            raise AssertionError(e)
