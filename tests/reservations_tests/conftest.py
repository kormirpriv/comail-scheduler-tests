import copy
import logging
import mimetypes
import os
import string
import random
import pytest

from tests.reservations_tests.helper import reservation_data_factory
from utils.api_client import APIClient
from utils.api_models.pool_weeks_models import PoolWeek
from utils.api_models.reservations_models import (
    Reservation,
    ReservationShort,
    ReservationResponse,
    ReservationNote,
    ReservationFile,
)
from utils.api_models.titles_models import Title

logger = logging.getLogger(__name__)

reservation_data = reservation_data_factory()


@pytest.fixture()
def reservation(
    api_client: APIClient, pool_weeks: list[PoolWeek], titles_active: list[Title]
) -> Reservation:
    data = copy.deepcopy(reservation_data)
    data["title"] = titles_active[0].id
    data["pool_week"] = pool_weeks[0].id
    response = api_client.post(endpoint="reservations/", json=data)
    response.raise_for_status()
    logger.info(f"Created reservation id: {response.json()['id']}")
    try:
        reservation = ReservationShort(**response.json())
        yield reservation
    except Exception as e:
        logger.error(e)
    finally:
        api_client.delete(endpoint=f"reservations/{response.json()['id']}")
        response.raise_for_status()
        logger.info(f"Removed reservation id: {response.json()['id']}")


@pytest.fixture()
def reservation_note(
    api_client: APIClient, reservation: Reservation
) -> ReservationNote:
    note = "".join(random.choices(string.ascii_letters + string.digits, k=10))
    response = api_client.post(
        endpoint=f"reservations/notes/",
        data={"note": note, "reservation": reservation.id},
    )

    try:
        note = ReservationNote(**response.json())
        yield note
    except Exception as e:
        logger.error(e)
    finally:
        response = api_client.delete(endpoint=f"reservations/notes/{note.id}/")
        response.raise_for_status()
        logger.info(f"Removed reservation note id: {note.id}")


@pytest.fixture()
def reservation_file(
    api_client: APIClient, reservation: Reservation
) -> ReservationFile:
    filepath = os.path.join("data", "Roles.pdf")
    mime_type = mimetypes.guess_type(filepath)[0]
    with open(filepath, "rb") as f:
        data = {
            "reservation": reservation.id,
            "type": "COVER",
        }
        files = {"file": (filepath, f, mime_type)}
        response = api_client.post(
            endpoint=f"reservations/files/upload/", files=files, data=data
        )
        try:
            file = ReservationFile(**response.json())
            yield file
        except Exception as e:
            logger.error(e)
        finally:
            response = api_client.delete(endpoint=f"reservations/files/{file.id}/")
            response.raise_for_status()
            logger.info(f"Removed reservation file id: {file.id}")


@pytest.fixture()
def reservation_list(api_client: APIClient) -> list[Reservation]:
    response = api_client.get(endpoint="reservations/")
    response.raise_for_status()
    reservations = ReservationResponse(**response.json()).results
    return reservations
