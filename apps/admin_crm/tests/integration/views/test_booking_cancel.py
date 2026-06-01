import pytest

from unittest.mock import patch

from django.urls import reverse

from apps.booking.models import Booking


@pytest.mark.django_db
def test_booking_cancel_view_success(
    client,
    admin_user,
    room,
    booking_factory,
):
    booking = booking_factory(room=room)
    booking.status = Booking.Status.PENDING
    booking.save()

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:booking_cancel",
            kwargs={"booking_id": booking.id},
        )
    )

    assert response.status_code == 200
    assert response.context["booking"].id == booking.id


@pytest.mark.django_db
@patch("apps.admin_crm.views.BookingService.change_status")
def test_booking_cancel_view_calls_service(
    mock_change_status,
    client,
    admin_user,
    room,
    booking_factory,
):
    booking = booking_factory(room=room)

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:booking_cancel",
            kwargs={"booking_id": booking.id},
        )
    )

    assert response.status_code == 200

    mock_change_status.assert_called_once_with(
        booking=booking,
        new_status=Booking.Status.CANCELLED,
        by_system=True,
        changed_by=admin_user,
    )


@pytest.mark.django_db
def test_booking_cancel_view_invalid_transition(
    client,
    admin_user,
    room,
    booking_factory,
):
    booking = booking_factory(room=room)
    booking.status = Booking.Status.COMPLETED
    booking.save()

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:booking_cancel",
            kwargs={"booking_id": booking.id},
        )
    )

    assert response.status_code == 400
    assert b"Invalid status transition" in response.content


@pytest.mark.django_db
@patch("apps.admin_crm.views.BookingService.change_status")
def test_booking_cancel_view_handles_value_error(
    mock_change_status,
    client,
    admin_user,
    room,
    booking_factory,
):
    booking = booking_factory(room=room)

    mock_change_status.side_effect = ValueError

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:booking_cancel",
            kwargs={"booking_id": booking.id},
        )
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_booking_cancel_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:booking_cancel",
            kwargs={"booking_id": 999999},
        )
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_booking_cancel_view_get_not_allowed(
    client,
    admin_user,
    room,
    booking_factory,
):
    booking = booking_factory(room=room)

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:booking_cancel",
            kwargs={"booking_id": booking.id},
        )
    )

    assert response.status_code == 405
