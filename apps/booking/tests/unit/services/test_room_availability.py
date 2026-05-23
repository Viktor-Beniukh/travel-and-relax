import pytest

from datetime import date, timedelta

from apps.booking.models import Booking
from apps.booking.services.room_availability import (
    is_room_available,
)


@pytest.mark.django_db
class TestIsRoomAvailable:

    def test_return_true_when_no_bookings(
        self,
        room,
    ):
        result = is_room_available(
            room=room,
            check_in=date.today(),
            check_out=date.today() + timedelta(days=2),
        )

        assert result is True

    def test_return_false_when_dates_overlap(
        self,
        room,
    ):
        Booking.objects.create(
            room=room,
            email="user@test.com",
            full_name="User",
            check_in=date.today(),
            check_out=date.today() + timedelta(days=3),
            total_price=300,
            price_per_night_snapshot=100,
            status=Booking.Status.CONFIRMED,
        )

        result = is_room_available(
            room=room,
            check_in=date.today() + timedelta(days=1),
            check_out=date.today() + timedelta(days=2),
        )

        assert result is False

    def test_return_true_when_dates_do_not_overlap(
        self,
        room,
    ):
        Booking.objects.create(
            room=room,
            email="user@test.com",
            full_name="User",
            check_in=date.today(),
            check_out=date.today() + timedelta(days=3),
            total_price=300,
            price_per_night_snapshot=100,
            status=Booking.Status.CONFIRMED,
        )

        result = is_room_available(
            room=room,
            check_in=date.today() + timedelta(days=3),
            check_out=date.today() + timedelta(days=5),
        )

        assert result is True

    def test_ignore_cancelled_bookings(
        self,
        room,
    ):
        Booking.objects.create(
            room=room,
            email="user@test.com",
            full_name="User",
            check_in=date.today(),
            check_out=date.today() + timedelta(days=3),
            total_price=300,
            price_per_night_snapshot=100,
            status=Booking.Status.CANCELLED,
        )

        result = is_room_available(
            room=room,
            check_in=date.today() + timedelta(days=1),
            check_out=date.today() + timedelta(days=2),
        )

        assert result is True

    def test_exclude_booking_id(
        self,
        room,
    ):
        booking = Booking.objects.create(
            room=room,
            email="user@test.com",
            full_name="User",
            check_in=date.today(),
            check_out=date.today() + timedelta(days=3),
            total_price=300,
            price_per_night_snapshot=100,
            status=Booking.Status.CONFIRMED,
        )

        result = is_room_available(
            room=room,
            check_in=date.today() + timedelta(days=1),
            check_out=date.today() + timedelta(days=2),
            exclude_booking_id=booking.id,
        )

        assert result is True
