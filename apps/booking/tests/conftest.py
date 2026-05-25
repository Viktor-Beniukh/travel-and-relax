import pytest

from apps.destinations.models import Room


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
