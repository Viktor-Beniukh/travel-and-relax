import pytest

from datetime import date, timedelta

from apps.booking.models import Booking
from apps.booking.services.get_booked_ranges import get_booked_ranges
from apps.destinations.models import Room


@pytest.mark.django_db
class TestGetBookedRanges:
    base = date(2026, 5, 23)

    def test_return_only_active_bookings(
        self,
        hotel,
    ):
        base = date(2026, 5, 23)

        room = Room.objects.create(
            name="Booking Room",
            slug="booking-room",
            hotel=hotel,
            capacity=2,
            price_per_night=100,
            is_available=True,
        )
        active_booking_1 = Booking.objects.create(
            room=room,
            email="user1@test.com",
            full_name="User 1",
            check_in=base,
            check_out=base + timedelta(days=2),
            total_price=300,
            price_per_night_snapshot=100,
            status=Booking.Status.PENDING,
        )

        active_booking_2 = Booking.objects.create(
            room=room,
            email="user2@test.com",
            full_name="User 2",
            check_in=base + timedelta(days=5),
            check_out=base + timedelta(days=7),
            total_price=200,
            price_per_night_snapshot=100,
            status=Booking.Status.CONFIRMED,
        )

        Booking.objects.create(
            room=room,
            email="user3@test.com",
            full_name="User 3",
            check_in=base + timedelta(days=10),
            check_out=base + timedelta(days=12),
            total_price=200,
            price_per_night_snapshot=100,
            status=Booking.Status.CANCELLED,
        )

        result = get_booked_ranges(room=room)

        assert result == [
            {
                "check_in": active_booking_1.check_in,
                "check_out": active_booking_1.check_out,
            },
            {
                "check_in": active_booking_2.check_in,
                "check_out": active_booking_2.check_out,
            },
        ]

    def test_return_json_format(
        self,
        room_book,
    ):
        booking = Booking.objects.create(
            room=room_book,
            email="user@test.com",
            full_name="User",
            check_in=date(2026, 5, 20),
            check_out=date(2026, 5, 25),
            total_price=500,
            price_per_night_snapshot=100,
            status=Booking.Status.CONFIRMED,
        )

        result = get_booked_ranges(
            room=room_book,
            as_json=True,
        )

        assert result == [
            {
                "check_in": booking.check_in.strftime("%Y-%m-%d"),
                "check_out": booking.check_out.strftime("%Y-%m-%d"),
            }
        ]

    def test_return_empty_list_when_no_active_bookings(
        self,
        room_book,
    ):
        base = date(2026, 5, 23)

        Booking.objects.create(
            room=room_book,
            email="user@test.com",
            full_name="User",
            check_in=base,
            check_out=base + timedelta(days=2),
            total_price=200,
            price_per_night_snapshot=100,
            status=Booking.Status.CANCELLED,
        )

        result = get_booked_ranges(room=room_book)

        assert result == []

    def test_return_empty_json_when_no_active_bookings(
        self,
        room_book,
    ):
        result = get_booked_ranges(
            room=room_book,
            as_json=True,
        )

        assert result == []
