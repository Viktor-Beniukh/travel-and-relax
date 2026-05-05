import pytest

from decimal import Decimal

from apps.destinations.models import Country, Destination, Hotel, Room


@pytest.fixture
def country(db):

    return Country.objects.create(
        name="Ukraine",
    )


@pytest.fixture
def destination(db, country):

    return Destination.objects.create(
        name="Bukovel",
        slug="bukovel",
        country=country,
    )


@pytest.fixture
def hotel(db, destination):

    return Hotel.objects.create(
        name="Test Hotel",
        slug="test-hotel",
        destination=destination,
    )


@pytest.fixture
def room(db, hotel):
    return Room.objects.create(
        name="Test Room",
        slug="test-room",
        capacity=3,
        hotel=hotel,
        price_per_night=Decimal("100.00"),
    )
