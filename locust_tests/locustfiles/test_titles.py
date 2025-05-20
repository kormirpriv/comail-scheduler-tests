import copy
import logging
import os
import time
import random

from locust import FastHttpUser, task, between, events
from pydantic import ValidationError
from faker import Faker

from locust_tests.common.api_client import APIClient
from locust_tests.common.conf import configuration_nf, auth_token_user_nf
from tests.pool_weeks_tests.helpers import pool_week_data_factory
from tests.titles_tests.helpers import title_data_factory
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


class TitleApiUser(FastHttpUser):
    wait_time = between(0.5, 1)
    connection_timeout = 60
    network_timeout = 180

    def __init__(self, environment):
        super().__init__(environment)
        self.auth_token_user = None
        self.configuration = None
        self.created_title = None
        self.titles = None

    def on_start(self):
        self.configuration = configuration_nf()
        self.auth_token_user = auth_token_user_nf()
        self.client = APIClient(self.client, self.auth_token_user)
        self.client.insecure = True
        self.created_title = shared_data.created_title
        self.titles = shared_data.titles

    @task
    def test_get_titles(self):
        endpoint = "titles/"
        response = self.client.get(endpoint)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

    @task
    def test_get_title(self):
        title_id = (
            self.created_title.id
            if self.created_title
            else random.choice(self.titles).id
        )
        endpoint = f"titles/{title_id}/"
        logger.info(endpoint)
        response = self.client.get(endpoint)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

    @task
    def test_upload_titles(self):
        filepath = os.path.join("data", "Customer_Data_Master_correct_mail_class.xlsx")
        endpoint = "titles/upload/from-file/"

        with open(filepath, "rb") as f:
            file = {"file_uploaded": f}
            response = self.client.post(endpoint, files=file)

        assert (
            response.status_code == 201
        ), f"Unexpected status code: {response.status_code, response.text}"

    @task
    def test_export_titles_xlsx(self):
        endpoint = "titles/export/"
        params = {"output_format": "xlsx"}
        response = self.client.get(endpoint, params)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

    @task
    def test_export_title_details(self):
        title_id = (
            self.created_title.id
            if self.created_title
            else random.choice(self.titles).id
        )
        endpoint = f"titles/{title_id}/report/details/pdf/"
        response = self.client.get(endpoint)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

    @task
    def test_put_title(self):
        title_id = (
            self.created_title.id
            if self.created_title
            else random.choice(self.titles).id
        )
        faker = Faker()
        title_data = title_data_factory()
        data = copy.deepcopy(title_data)
        data["accessed_by"] = self.titles[0].accessed_by.id
        customers = self.client.get(endpoint="tenants/customers/")
        data["customer"] = customers.json()[1]["id"]
        data["title"] = f"test-title-{faker.unique.uuid4()}"
        response = self.client.put(endpoint=f"titles/{title_id}/", data=data)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

    @task
    def get_titles_shortlist(self):
        endpoint = "titles/shortlist/"
        response = self.client.get(endpoint)

        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"
