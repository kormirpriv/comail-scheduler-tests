import logging
import mimetypes
import os
from typing import Type, TypeVar, Union

from tests.reservations_tests.helper import reservation_data_factory
from tests.titles_tests.helpers import title_data_factory
from utils.api_models.pool_weeks_models import PoolWeek, PoolWeeksResponse
from utils.api_models.reservations_models import (
    Reservation,
    ReservationShort,
    ReservationNote,
    ReservationFile,
)
from tests.pool_weeks_tests.helpers import pool_week_data_factory

from utils.api_models.titles_models import Title, CreateTitleResponse

logger = logging.getLogger(__name__)
T = TypeVar("T")


class ResourceCreator:
    def __init__(self, client, headers):
        self.client = client
        self.headers = headers

    # ----- GENERIC FETCH -----
    def fetch(self, endpoint: str, model: Type[T]) -> list[T]:
        resp = self.client.get(endpoint, headers=self.headers)
        resp.raise_for_status()
        response_data = resp.json()
        if "results" in response_data:
            results = response_data["results"]
        else:
            results = response_data
        return [model(**item) for item in results]

    # ----- GENERIC CREATE -----
    def create(
        self, endpoint: str, data: dict, model: Type[T], files: dict = None
    ) -> T:
        if files:
            resp = self.client.post(
                endpoint, data=data, files=files, headers=self.headers
            )
        else:
            resp = self.client.post(endpoint, json=data, headers=self.headers)

        resp.raise_for_status()
        logger.info(
            f"Created resource type: {model.__name__} with id: {resp.json().get('id')}"
        )
        return model(**resp.json())

    # ----- SPECIFIC METHODS -----
    def get_pool_weeks(self) -> list[PoolWeek]:
        return self.fetch("pool-weeks/", PoolWeek)

    def get_titles(self) -> list[Title]:
        return self.fetch("titles/", Title)

    def create_title(self, **kwargs) -> CreateTitleResponse:
        title_data = title_data_factory()
        title_data["accessed_by"] = kwargs["accessed_by"]
        customers = self.client.get("tenants/customers/", headers=self.headers).json()
        title_data["customer"] = customers[1]["id"]
        return self.create("titles/", title_data, CreateTitleResponse)

    def fetch_reservations(self) -> list[Reservation]:
        return self.fetch("reservations/", Reservation)

    def create_reservation(self, *args, **kwargs) -> ReservationShort:
        reservation_data = reservation_data_factory()
        title_id = kwargs.get("title_id")
        pool_week_id = kwargs.get("pool_week_id")
        reservation_data["title"] = title_id
        reservation_data["pool_week"] = pool_week_id
        return self.create("reservations/", reservation_data, ReservationShort)

    def create_pool_week(self, *args, **kwargs) -> PoolWeek:
        pool_week_data = pool_week_data_factory()
        return self.create("pool-weeks/", pool_week_data, PoolWeek)

    def fetch_reservation_notes(self) -> list[ReservationNote]:
        return self.fetch("reservations/notes/", ReservationNote)

    def create_reservation_note(self, note_data: dict) -> ReservationNote:
        return self.create("reservations/notes/", note_data, ReservationNote)

    def fetch_reservation_files(self) -> list[ReservationFile]:
        return self.fetch("reservations/files/", ReservationFile)

    def create_reservation_file(
        self, reservation: Reservation | ReservationShort, filepath: str
    ) -> ReservationFile:
        mime_type = mimetypes.guess_type(filepath)[0]
        with open(filepath, "rb") as f:
            file_data = {
                "reservation": reservation.id,
                "type": "COVER",
            }
            files = {"file": (os.path.basename(filepath), f, mime_type)}
            return self.create(
                "reservations/files/upload/", file_data, ReservationFile, files=files
            )
