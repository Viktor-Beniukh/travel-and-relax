from datetime import date, timedelta
from decimal import Decimal

import pytest

from apps.booking.models import Booking
from apps.reviews.models import HotelReview, HotelReaction


@pytest.fixture
def hotel_review(db, booking_user, hotel, user):
    return HotelReview.objects.create(
        user=user,
        booking=booking_user,
        hotel=hotel,
        rating=5
    )


@pytest.fixture
def reply_review(
    db,
    user,
    hotel,
    hotel_review
):
    return HotelReview.objects.create(
        user=user,
        hotel=hotel,
        parent=hotel_review,
        comment="Reply"
    )


@pytest.fixture
def hotel_reaction(db, hotel, user):
    return HotelReaction.objects.create(
        user=user,
        hotel=hotel,
        is_like=True
    )


@pytest.fixture
def booking_complete(db, room, user):
    base = date(2026, 5, 1)

    return Booking.objects.create(
        room=room,
        user=user,
        email="",
        full_name="",
        check_in=base + timedelta(days=10),
        check_out=base + timedelta(days=13),
        total_price=Decimal("300.00"),
        price_per_night_snapshot=Decimal("100.00"),
        status=Booking.Status.COMPLETED,
        payment_status=Booking.PaymentStatus.PAID,
    )
