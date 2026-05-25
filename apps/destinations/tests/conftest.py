import pytest

from decimal import Decimal

from apps.destinations.models import Destination, Hotel, Room


@pytest.fixture
def another_destination(db, country):
    return Destination.objects.create(
        name="Bukovel-1",
        slug="bukovel-1",
        country=country,
        is_active=True,
    )


@pytest.fixture
def another_hotel(db, destination):
    return Hotel.objects.create(
        name="Test Hotel 1",
        slug="test-hotel-1",
        destination=destination,
        is_active=True,
    )


@pytest.fixture
def another_room(db, hotel):
    return Room.objects.create(
        name="Test Room 1",
        slug="test-room-1",
        capacity=3,
        hotel=hotel,
        price_per_night=Decimal("100.00"),
        is_available=True
    )
