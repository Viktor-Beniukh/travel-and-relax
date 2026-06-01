import json
import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_booking_notes_edit_view_get(
    client,
    admin_user,
    room,
    booking_factory,
):
    booking = booking_factory(room=room)

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:booking_note_edit",
            kwargs={"booking_id": booking.id},
        )
    )

    assert response.status_code == 200
    assert "form" in response.context
    assert response.context["booking"] == booking

    assert response.headers["HX-Trigger"] == json.dumps({
        "openBookingNoteModal": True
    })


@pytest.mark.django_db
def test_booking_notes_edit_view_updates_timestamp_when_changed(
    client,
    admin_user,
    room,
    booking_factory,
):
    booking = booking_factory(room=room)
    booking.notes = "old note"
    booking.save()

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:booking_note_edit",
            kwargs={"booking_id": booking.id},
        ),
        {
            "notes": "new note",
        },
    )

    assert response.status_code == 200

    booking.refresh_from_db()

    assert booking.notes == "new note"
    assert booking.last_note_update is not None


@pytest.mark.django_db
def test_booking_notes_edit_view_does_not_update_timestamp_if_notes_same(
    client,
    admin_user,
    room,
    booking_factory,
):
    booking = booking_factory(room=room)
    booking.notes = "same note"
    booking.save()

    old_time = booking.last_note_update

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:booking_note_edit",
            kwargs={"booking_id": booking.id},
        ),
        {
            "notes": "same note",
        },
    )

    assert response.status_code == 200

    booking.refresh_from_db()

    assert booking.last_note_update == old_time


@pytest.mark.django_db
def test_booking_notes_edit_view_invalid_form(
    client,
    admin_user,
    room,
    booking_factory,
):
    booking = booking_factory(room=room)

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:booking_note_edit",
            kwargs={"booking_id": booking.id},
        ),
        {"notes": ""},
    )

    assert response.status_code == 200

    assert "booking" in response.context
