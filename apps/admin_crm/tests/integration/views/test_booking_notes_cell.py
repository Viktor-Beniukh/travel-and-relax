import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_booking_notes_cell_view_success(
    client,
    admin_user,
    room,
    booking_factory,
):
    booking = booking_factory(room=room)

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:booking_note_cell",
            kwargs={"booking_id": booking.id},
        )
    )

    assert response.status_code == 200
    assert "booking" in response.context
    assert response.context["booking"] == booking


@pytest.mark.django_db
def test_booking_notes_cell_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:booking_note_cell",
            kwargs={"booking_id": 999999},
        )
    )

    assert response.status_code == 404
