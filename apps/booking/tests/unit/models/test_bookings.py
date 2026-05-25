import pytest

from datetime import date, timedelta

from unittest.mock import Mock, patch

from django.core.exceptions import ValidationError
from django.utils import timezone

from apps.booking.models import Booking


@pytest.mark.django_db
def test_guests_cannot_exceed_room_capacity(room):
    booking = Booking(
        room=room,
        check_in=date.today() + timedelta(days=1),
        check_out=date.today() + timedelta(days=3),
        guests_count=room.capacity + 1,
    )

    with pytest.raises(ValidationError):
        booking.full_clean()


def test_check_out_must_be_after_check_in(room):
    booking = Booking(
        room=room,
        check_in=date.today() + timedelta(days=5),
        check_out=date.today() + timedelta(days=5),
    )

    with pytest.raises(ValidationError):
        booking.full_clean()


def test_guest_booking_requires_name_and_email(room):
    booking = Booking(
        room=room,
        check_in=date.today() + timedelta(days=1),
        check_out=date.today() + timedelta(days=3),
    )

    with pytest.raises(ValidationError):
        booking.full_clean()


@pytest.mark.django_db
def test_total_price_is_calculated(room):
    with patch(
        "apps.booking.models.calculate_booking_total_price"
    ) as mock_calc:

        mock_calc.return_value = Mock(total=500)

        booking = Booking.objects.create(
            room=room,
            email="guest@user.com",
            full_name="Guest User",
            check_in=date.today() + timedelta(days=1),
            check_out=date.today() + timedelta(days=3),
        )

    assert booking.total_price == 500
    assert booking.remaining_amount == 500


def test_total_price_not_recalculated_if_dates_unchanged(
    booking
):
    with patch(
        "apps.booking.models.calculate_booking_total_price"
    ) as mock_calc:

        booking.notes = "Updated"
        booking.save()

    mock_calc.assert_not_called()


def test_nights_property(booking):
    assert booking.nights == 3


def test_customer_email_from_guest(room):
    booking = Booking(
        room=room,
        email="guest@test.com",
        full_name="Guest",
        check_in=date.today() + timedelta(days=1),
        check_out=date.today() + timedelta(days=3),
    )

    assert booking.customer_email == "guest@test.com"


def test_customer_name_from_guest(room):
    booking = Booking(
        room=room,
        email="guest@test.com",
        full_name="Guest",
        check_in=date.today() + timedelta(days=1),
        check_out=date.today() + timedelta(days=3),
    )

    assert booking.customer_name == "Guest"


def test_user_can_cancel_future_booking(
    booking
):
    booking.status = Booking.Status.CONFIRMED
    booking.check_in = timezone.now().date() + timedelta(days=5)

    assert booking.can_user_cancel() is True


def test_can_review(booking):
    booking.review_opened_at = timezone.now()

    assert booking.can_review() is True


def test_can_be_expired(booking):
    booking.status = Booking.Status.CONFIRMED
    booking.payment_status = booking.PaymentStatus.PARTIALLY_PAID

    assert booking.can_be_expired() is True
