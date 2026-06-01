import pytest

from unittest.mock import patch

from django.urls import reverse

from apps.booking.models import Booking


@pytest.mark.django_db
def test_booking_confirm_view_success(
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
            "admin_crm:booking_confirm",
            kwargs={"booking_id": booking.id},
        )
    )

    assert response.status_code == 200
    assert response.context["booking"].id == booking.id


@pytest.mark.django_db
@patch("apps.admin_crm.views.BookingService.change_status")
def test_booking_confirm_view_calls_service(
    mock_change_status,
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
            "admin_crm:booking_confirm",
            kwargs={"booking_id": booking.id},
        )
    )

    assert response.status_code == 200

    mock_change_status.assert_called_once_with(
        booking=booking,
        new_status=Booking.Status.CONFIRMED,
        by_system=True,
        changed_by=admin_user,
    )


@pytest.mark.django_db
def test_booking_confirm_view_bad_status(
    client,
    admin_user,
    room,
    booking_factory,
):
    booking = booking_factory(room=room)
    booking.status = Booking.Status.CONFIRMED
    booking.save()

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:booking_confirm",
            kwargs={"booking_id": booking.id},
        )
    )

    assert response.status_code == 400
    assert b"Cannot confirm this booking" in response.content


@pytest.mark.django_db
def test_booking_confirm_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:booking_confirm",
            kwargs={"booking_id": 999999},
        )
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_booking_confirm_view_get_not_allowed(
    client,
    admin_user,
    room,
    booking_factory,
):
    booking = booking_factory(room=room)

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:booking_confirm",
            kwargs={"booking_id": booking.id},
        )
    )

    assert response.status_code == 405
