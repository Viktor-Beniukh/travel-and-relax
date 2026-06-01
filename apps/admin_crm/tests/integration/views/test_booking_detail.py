import json

import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_booking_detail_view_success(
    client,
    admin_user,
    room,
    booking_factory,
):
    booking = booking_factory(room=room)

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:booking_detail",
            kwargs={"booking_id": booking.id},
        )
    )

    assert response.status_code == 200
    assert "booking" in response.context
    assert response.context["booking"] == booking


@pytest.mark.django_db
def test_booking_detail_view_updates_last_note_read(
    client,
    admin_user,
    room,
    booking_factory,
):
    booking = booking_factory(room=room)
    booking.notes = "Important note"
    booking.last_note_read = None
    booking.save()

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:booking_detail",
            kwargs={"booking_id": booking.id},
        )
    )

    booking.refresh_from_db()

    assert response.status_code == 200
    assert booking.last_note_read is not None


@pytest.mark.django_db
def test_booking_detail_view_without_notes(
    client,
    admin_user,
    room,
    booking_factory,
):
    booking = booking_factory(room=room)
    booking.notes = ""
    booking.last_note_read = None
    booking.save()

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:booking_detail",
            kwargs={"booking_id": booking.id},
        )
    )

    booking.refresh_from_db()

    assert response.status_code == 200
    assert booking.last_note_read is None


@pytest.mark.django_db
def test_booking_detail_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:booking_detail",
            kwargs={"booking_id": 999999},
        )
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_booking_detail_view_sets_hx_trigger(
    client,
    admin_user,
    room,
    booking_factory,
):
    booking = booking_factory(room=room)

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:booking_detail",
            kwargs={"booking_id": booking.id},
        )
    )

    trigger = json.loads(response["HX-Trigger"])

    assert trigger == {
        "bookingNotesRead": {
            "booking_id": booking.id,
        }
    }
