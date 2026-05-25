import pytest

from unittest.mock import Mock

from apps.booking.admin import BookingAdmin
from apps.booking.models import Booking


@pytest.mark.django_db
def test_customer_returns_username(
    rf, booking_user, admin_user
):
    admin = BookingAdmin(Booking, Mock())

    result = admin.customer(booking_user)

    assert result == booking_user.user.username


@pytest.mark.django_db
def test_customer_returns_email_for_guest(
    rf, booking, admin_user
):
    admin = BookingAdmin(Booking, Mock())

    result = admin.customer(booking)

    assert result == booking.email
