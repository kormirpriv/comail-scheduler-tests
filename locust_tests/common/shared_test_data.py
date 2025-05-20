import mimetypes
import os

from locust import events

import logging
import random, string

from locust_tests.common.conf import auth_token_user_nf
from locust_tests.common.resource_creator import ResourceCreator
from locust_tests.common.resource_deleter import ResourceDeleter
from tests.reservations_tests.helper import reservation_data_factory
from utils.api_models.pool_weeks_models import PoolWeek
from utils.api_models.reservations_models import (
    ReservationShort,
    ReservationNote,
    ReservationFile,
)
from utils.api_models.titles_models import Title

logger = logging.getLogger(__name__)


titles: list[Title] = []
created_title: Title | None = None
pool_weeks: list[PoolWeek] = []
created_pool_week: PoolWeek | None = None
reservations: list[ReservationShort] = []
reservation_notes: list[ReservationNote] = []
reservation_files: list[ReservationFile] = []
created_reservation: ReservationShort | None = None
created_reservation_note: ReservationNote | None = None
created_reservation_file: ReservationFile | None = None


@events.init.add_listener
def on_locust_init(environment, **kwargs):
    logger.info("🔧 Loading shared test data...")
    logger.info(f"Using host: {environment.parsed_options.host}")

    user_class = environment.runner.user_classes[0]
    user_class.host = environment.parsed_options.host
    headers = {"Authorization": f"Bearer {auth_token_user_nf()}"}
    temp_user = user_class(environment)
    client = temp_user.client
    creator = ResourceCreator(client, headers)
    # Pool weeks
    global pool_weeks
    pool_weeks = creator.get_pool_weeks()

    global created_pool_week
    created_pool_week = creator.create_pool_week()

    # Titles
    global titles
    titles = creator.get_titles()

    # Create one title (used by all users)
    global created_title
    created_title = creator.create_title(accessed_by=titles[0].accessed_by.id)

    # Fetch existing reservations
    global reservations
    reservations = creator.fetch_reservations()

    # Create one reservation
    global created_reservation
    created_reservation = creator.create_reservation(
        title_id=created_title.id, pool_week_id=pool_weeks[0].id
    )

    # Create reservation note
    global created_reservation_note
    created_reservation_note = creator.create_reservation_note(
        {"note": "Sample note", "reservation": created_reservation.id}
    )

    # Create reservation file
    global created_reservation_file
    created_reservation_file = creator.create_reservation_file(
        reservation=created_reservation, filepath=os.path.join("data", "Roles.pdf")
    )


@events.test_stop.add_listener
def cleanup_shared_data(environment, **kwargs):
    logger.info("Cleaning up shared test data...")
    user_class = environment.runner.user_classes[0]
    user_class.host = environment.parsed_options.host
    headers = {"Authorization": f"Bearer {auth_token_user_nf()}"}
    temp_user = user_class(environment)
    client = temp_user.client

    deleter = ResourceDeleter(client, headers)
    deleter.add(
        "reservations/files/", created_reservation_file, label="Reservation File"
    )
    deleter.add(
        "reservations/notes/", created_reservation_note, label="Reservation Note"
    )
    deleter.add("reservations/", created_reservation, label="Reservation")
    deleter.add("titles/", created_title, label="Title")
    deleter.add("pool-weeks/", created_pool_week, label="Pool Weeks")
    deleter.execute()
