import pytest

from decimal import Decimal

from apps.destinations.models import Country, Destination, Hotel, Room, HotelImage


@pytest.fixture
def country(db):

    return Country.objects.create(
        name="Ukraine",
        slug="ukraine",
        code="UA",
    )


@pytest.fixture
def destination(db, country):

    return Destination.objects.create(
        name="Bukovel",
        slug="bukovel",
        country=country,
        is_active=True,
    )


@pytest.fixture
def hotel(db, destination):

    return Hotel.objects.create(
        name="Test Hotel",
        slug="test-hotel",
        destination=destination,
        is_active=True,
    )


@pytest.fixture
def hotel_image(db, hotel):
    return HotelImage.objects.create(
        hotel=hotel,
        is_main=True,
        image="test.jpg",
    )


@pytest.fixture
def room(db, hotel):
    return Room.objects.create(
        name="Test Room",
        slug="test-room",
        capacity=3,
        hotel=hotel,
        price_per_night=Decimal("100.00"),
        is_available=True
    )


@pytest.fixture
def user(db, django_user_model):
    return django_user_model.objects.create_user(
        username="testuser",
        email="test@test.com",
        password="testpass123",
    )


@pytest.fixture
def other_user(db, django_user_model):
    return django_user_model.objects.create_user(
        username="other_user",
        email="other@test.com",
        password="testpass123",
    )
