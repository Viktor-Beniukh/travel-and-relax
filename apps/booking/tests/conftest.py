import pytest

from datetime import date, timedelta

from decimal import Decimal

from apps.booking.models import Booking
from apps.destinations.models import Room
from apps.payments.models import Payment


@pytest.fixture
def booking(db, room):
    return Booking.objects.create(
        room=room,
        email="guest@user.com",
        full_name="Guest User",
        check_in=date.today(),
        check_out=date.today() + timedelta(days=3),
        total_price=Decimal("300.00"),
        price_per_night_snapshot=Decimal("100.00"),
        status=Booking.Status.PENDING,
        payment_status=Booking.PaymentStatus.PENDING,
    )


@pytest.fixture
def booking_user(db, room, user):
    return Booking.objects.create(
        room=room,
        user=user,
        email="",
        full_name="",
        check_in=date.today() + timedelta(days=3),
        check_out=date.today() + timedelta(days=5),
        total_price=Decimal("300.00"),
        price_per_night_snapshot=Decimal("100.00"),
        status=Booking.Status.PENDING,
    )


@pytest.fixture
def payment_factory():
    def create_payment(booking, amount, status=Payment.PaymentStatus.SUCCEEDED):
        return Payment.objects.create(
            booking=booking,
            amount=amount,
            status=status,
        )
    return create_payment


@pytest.fixture
def room_book(db, hotel):
    return Room.objects.create(
        name="Booking Room",
        slug="booking-room",
        hotel=hotel,
        capacity=2,
        price_per_night=100,
        is_available=True,
    )
