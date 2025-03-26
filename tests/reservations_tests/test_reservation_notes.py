import logging
import string
import random

import pytest
from pydantic import ValidationError

from utils.api_client import APIClient
from utils.api_models.reservations_models import Reservation, ReservationNote

logger = logging.getLogger(__name__)


class TestReservationsNotes:
    @pytest.mark.test_case_id("15700")
    def test_get_all_notes(
        self,
        api_client: APIClient,
        reservation_note: ReservationNote,
    ):
        get_response = api_client.get(endpoint=f"reservations/notes/")

        try:
            data = [ReservationNote(**item) for item in get_response.json()]
        except ValidationError as e:
            logger.error(f"Unexpected response for get 'reservations/notes/':{e}")
            raise AssertionError(e)

        assert (
            reservation_note in data
        ), f"Could not find reservation note {reservation_note}."

    @pytest.mark.test_case_id("15310")
    def test_post_note_to_reservation(
        self,
        api_client: APIClient,
        reservation_note: ReservationNote,
    ):
        note = "".join(random.choices(string.ascii_letters + string.digits, k=10))
        response = api_client.post(
            endpoint=f"reservations/notes/",
            data={"note": note, "reservation": reservation_note.reservation},
        )

        assert (
            response.status_code == 201
        ), f"Unexpected status code: {response.status_code}, text: {response.text}"

        try:
            response_data = ReservationNote(**response.json())
        except ValidationError as e:
            logger.error(f"Unexpected response for post 'reservations/notes/':{e}")
            raise AssertionError(e)

        assert (
            response_data.note == note
        ), f"Note {response_data.note} is different from the expected note: {note}"

    def test_get_note(
        self,
        api_client: APIClient,
        reservation_note: ReservationNote,
    ):
        get_response = api_client.get(
            endpoint=f"reservations/notes/{reservation_note.id}/"
        )

        assert get_response.status_code == 200

        try:
            retrieved_note = ReservationNote(**get_response.json())
        except ValidationError as e:
            logger.error(f"Unexpected response for get 'reservations/notes/id':{e}")
            raise AssertionError(e)

        assert (
            retrieved_note == reservation_note
        ), f"Note {retrieved_note} is different from the expected note: {reservation_note}"

    @pytest.mark.test_case_id("15311")
    def test_put_reservation_note(
        self,
        api_client: APIClient,
        reservation_note: ReservationNote,
    ):

        new_note = "".join(random.choices(string.ascii_letters + string.digits, k=10))
        put_response = api_client.put(
            endpoint=f"reservations/notes/{reservation_note.id}/",
            data={"note": new_note, "reservation": reservation_note.reservation},
        )

        assert put_response.status_code == 200

        try:
            put_response_data = ReservationNote(**put_response.json())
        except ValidationError as e:
            logger.error(f"Unexpected response for put 'reservations/notes/id':{e}")
            raise AssertionError(e)

        assert (
            put_response_data.note == new_note
        ), f"Note {put_response_data.note} is different from the expected note: {reservation_note}"

    @pytest.mark.test_case_id("15701")
    def test_patch_reservation_note(
        self,
        api_client: APIClient,
        reservation_note: ReservationNote,
    ):

        patch_response = api_client.patch(
            endpoint=f"reservations/notes/{reservation_note.id}/"
        )

        assert patch_response.status_code == 200

        try:
            patch_response_data = ReservationNote(**patch_response.json())
        except ValidationError as e:
            logger.error(f"Unexpected response for patch 'reservations/notes/id':{e}")
            raise AssertionError(e)

        assert (
            patch_response_data.note == reservation_note.note
        ), f"Note {patch_response_data} is different from the expected note: {reservation_note}"

    @pytest.mark.test_case_id("15702")
    def test_delete_reservation_note(
        self, api_client: APIClient, reservation: Reservation
    ):
        note = "".join(random.choices(string.ascii_letters + string.digits, k=10))
        response = api_client.post(
            endpoint=f"reservations/notes/",
            data={"note": note, "reservation": reservation.id},
        )

        response_data = ReservationNote(**response.json())
        delete_response = api_client.delete(
            endpoint=f"reservations/notes/{response_data.id}/"
        )

        assert delete_response.status_code == 204

    @pytest.mark.test_case_id("15703")
    def test_get_reservation_notes(
        self, api_client: APIClient, reservation: Reservation
    ):
        note_1 = "".join(random.choices(string.ascii_letters + string.digits, k=10))
        note_2 = "".join(random.choices(string.ascii_letters + string.digits, k=10))
        api_client.post(
            endpoint=f"reservations/notes/",
            data={"note": note_1, "reservation": reservation.id},
        )

        api_client.post(
            endpoint=f"reservations/notes/",
            data={"note": note_2, "reservation": reservation.id},
        )

        get_response = api_client.get(endpoint=f"reservations/{reservation.id}/notes/")

        data = [ReservationNote(**item) for item in get_response.json()]
        assert (
            data[0].note == note_1
        ), f"Note {data[0].note} is different from the expected note: {note_1}"
        assert (
            data[1].note == note_2
        ), f"Note {data[1].note} is different from the expected note: {note_2}"
