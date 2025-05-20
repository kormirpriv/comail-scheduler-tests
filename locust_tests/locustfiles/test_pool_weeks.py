import copy
import logging
import os
import time
from random import random

from locust import FastHttpUser, task, between, events
from pydantic import ValidationError

from locust_tests.common.api_client import APIClient
from locust_tests.common.conf import configuration_nf, auth_token_user_nf
from tests.pool_weeks_tests.helpers import pool_week_data_factory
from utils.api_models.pool_weeks_models import PoolWeek, PoolWeeksResponse
import locust_tests.common.shared_test_data as shared_data

logger = logging.getLogger(__name__)


@events.request.add_listener
def log_failure(
    request_type, name, response_time, response_length, exception, context, **kwargs
):
    if exception:
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        logger.error(f"Error [{ts}] - {name}: {exception}")


class PoolWeekApiUser(FastHttpUser):
    wait_time = between(0.5, 1)
    connection_timeout = 60
    network_timeout = 180

    def __init__(self, environment):
        super().__init__(environment)
        self.auth_token_user = None
        self.configuration = None
        self.created_pool_week = None
        self.pool_weeks = None

    def on_start(self):
        self.configuration = configuration_nf()
        self.auth_token_user = auth_token_user_nf()
        self.client = APIClient(self.client, self.auth_token_user)
        self.client.insecure = True
        self.created_pool_week = shared_data.created_pool_week
        self.pool_weeks = shared_data.pool_weeks

    @task
    def test_get_pool_weeks(self):
        endpoint = "pool-weeks/"
        response = self.client.get(endpoint)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

    @task
    def test_export_pool_weeks_user(self):
        endpoint = "pool-weeks/export/"
        response = self.client.get(endpoint, params={"output_format": "pdf"})
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

    @task
    def test_upload_pool_weeks(self):
        filepath = os.path.join("data", "pool_weeks.xlsx")
        endpoint = "pool-weeks/upload/from-file/"

        with open(filepath, "rb") as f:
            file = {"file_uploaded": f}
            response = self.client.post(endpoint, files=file)

        assert (
            response.status_code == 201
        ), f"Unexpected status code: {response.status_code}"

    @task
    def test_put_pool_weeks(self):
        pool_week_id = (
            self.created_pool_week.id
            if self.created_pool_week
            else random.choice(self.pool_weeks).id
        )
        data = pool_week_data_factory()
        response = self.client.put(endpoint=f"/pool-weeks/{pool_week_id}/", data=data)
        assert response.status_code == 200
