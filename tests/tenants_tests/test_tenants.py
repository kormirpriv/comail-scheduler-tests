import logging

import pytest

from utils.api_client import APIClient
from utils.api_models.activity_logs_models import ActivityLogsResponse
from utils.api_models.pool_weeks_models import PoolWeek
from utils.api_models.reservations_models import Reservation
from utils.api_models.titles_models import Title

logger = logging.getLogger(__name__)


class TestTenants:

    @pytest.mark.test_case_id("16101")
    def test_get_title_in_permitted_tenant(self, api_client: APIClient, title: Title):
        title_id = title.id

        response = api_client.get(f"titles/{title_id}/")
        assert response.status_code == 200, (
            f"Endpoint: titles/{title_id}/. Expected status 200 when accessing title in permitted tenant, but got {response.status_code}"
            f"{response.text}"
        )

    @pytest.mark.test_case_id("16136")
    def test_get_title_in_non_permitted_tenant(
        self,
        api_client_user_non_enru: APIClient,
        title: Title,
    ):
        title_id = title.id
        response = api_client_user_non_enru.get(f"titles/{title_id}/")
        assert (
            response.status_code == 404
        ), f"Endpoint: titles/{title_id}/. Expected status 404 when accessing title in non-permitted tenant, but got {response.status_code} {response.text}"

    @pytest.mark.test_case_id("16137")
    def test_get_reservation_in_permitted_tenant(
        self,
        api_client: APIClient,
        reservation: Reservation,
    ):
        reservation_id = reservation.id
        endpoint = f"reservations/{reservation_id}/"
        response = api_client.get(endpoint)
        assert (
            response.status_code == 200
        ), f"Endpoint: {endpoint}. Expected status 200 when accessing reservation in permitted tenant, but got {response.status_code}, {response.text}"

    @pytest.mark.test_case_id("16138")
    def test_get_reservation_in_non_permitted_tenant(
        self,
        api_client_user_non_enru: APIClient,
        reservation: Reservation,
    ):
        reservation_id = reservation.id
        endpoint = f"reservations/{reservation_id}/"
        response = api_client_user_non_enru.get(endpoint)
        assert (
            response.status_code == 404
        ), f"Endpoint: {endpoint}. Expected status 404 when accessing reservation in non-permitted tenant, but got {response.status_code}, {response.text}"

    @pytest.mark.test_case_id("16141")
    def test_get_pool_weeks_match_in_both_tenants(
        self, pool_weeks_non_enru: list[PoolWeek], pool_weeks: list[PoolWeek]
    ):
        assert (
            pool_weeks_non_enru == pool_weeks
        ), f"Returned pool weeks from both tenants are not the same. {pool_weeks_non_enru} != {pool_weeks}"

    @pytest.mark.test_case_id("16139")
    def test_activity_logs_visible_to_permitted_tenant(
        self, api_client: APIClient, title: Title
    ):
        response = api_client.get(
            endpoint="activity-logs/", params={"search": title.id}
        )

        assert (
            response.status_code == 200
        ), f"Expected status 200 but got {response.status_code}. Endpoint: 'activity-logs/', tenant: ENRU, Response: {response.text} "

        try:
            activity_logs = ActivityLogsResponse(**response.json())
        except ValueError as e:
            logger.error(f"Unexpected response for activity logs:{e}")
            raise AssertionError(e)
        object_ids = [activity_log.object_id for activity_log in activity_logs.results]
        assert (
            title.id in object_ids
        ), f"Title id {title.id} not found in activity logs response"

    @pytest.mark.test_case_id("16140")
    def test_activity_logs_hidden_from_non_permitted_tenant(
        self, api_client_user_non_enru: APIClient, title: Title
    ):
        response = api_client_user_non_enru.get(
            endpoint="activity-logs/", params={"search": title.id}
        )
        assert (
            response.status_code == 200
        ), f"Expected status 200 but got {response.status_code}. Endpoint: 'activity-logs/', tenant: SQ3, Response: {response.text} "

        if response.json()["results"] != []:
            try:
                activity_logs = ActivityLogsResponse(**response.json())
            except ValueError as e:
                logger.error(f"Unexpected response for activity logs:{e}")
                raise AssertionError(e)
            object_ids = [
                activity_log.object_id for activity_log in activity_logs.results
            ]
            assert (
                title.id not in object_ids
            ), f"Found title created in enru tenant in activity logs response in non-enru tenant, title id - {title.id}, activity logs - {activity_logs}"
