import logging
import random
import time
from locust import FastHttpUser, task, between, events

from locust_tests.common.api_client import APIClient
from locust_tests.common.conf import auth_token_user_nf, configuration_nf
import locust_tests.common.shared_test_data as shared_data


logger = logging.getLogger(__name__)


@events.request.add_listener
def log_failure(
    request_type, name, response_time, response_length, exception, context, **kwargs
):
    if exception:
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        logger.error(f"Error [{ts}] - {name}: {exception}")


class ReservationApiUser(FastHttpUser):
    def __init__(self, environment):
        super().__init__(environment)
        self.configuration = None
        self.pool_weeks = None
        self.title = None
        self.created_reservation = None
        self.auth_token_user = None
        self.client = self.client
        self.reservations = None
        self.reservation_file = None
        self.reservation_note = None

    wait_time = between(0.5, 1)

    def on_start(self):
        self.configuration = configuration_nf()
        self.auth_token_user = auth_token_user_nf()
        self.client = APIClient(self.client, self.auth_token_user)
        self.client.insecure = True
        # shared data prepared in shared_test_data.py
        self.created_reservation = shared_data.created_reservation
        self.title = shared_data.created_title
        self.pool_weeks = shared_data.pool_weeks
        self.reservations = shared_data.reservations
        self.reservation_note = shared_data.created_reservation_note
        self.reservation_file = shared_data.created_reservation_file

    @task
    def test_get_reservations_list(self):
        endpoint = "reservations/"
        response = self.client.get(endpoint)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

    @task
    def test_get_reservation(self):
        reservation_id = (
            self.created_reservation.id
            if self.created_reservation
            else random.choice(self.reservations)
        )
        endpoint = f"reservations/{reservation_id}/"
        response = self.client.get(endpoint)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

    @task
    def test_get_reservations_files(self):
        endpoint = "reservations/files/"
        response = self.client.get(endpoint)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

    @task
    def test_get_reservation_file(self):
        endpoint = f"reservations/files/{self.reservation_file.id}/"
        response = self.client.get(endpoint)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

    @task
    def test_get_reservations_notes(self):
        endpoint = "reservations/notes/"
        response = self.client.get(endpoint)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

    @task
    def test_get_reservation_note(self):

        endpoint = f"reservations/notes/{self.reservation_note.id}/"
        response = self.client.get(endpoint)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

    @task
    def test_export_reservations_csv(self):
        endpoint = "reservations/export/"
        response = self.client.get(endpoint)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"

    @task
    def test_export_reservations_xlsx(self):
        endpoint = "reservations/export/"
        params = {"output_format": "xlsx"}
        response = self.client.get(endpoint, params)
        assert (
            response.status_code == 200
        ), f"Unexpected status code: {response.status_code}"
