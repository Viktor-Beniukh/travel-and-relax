import pytest

from django.core.cache import cache
from django.test import RequestFactory
from django.urls import reverse

from apps.destinations.models import (
    Room,
)

from apps.destinations.services.rooms_filter_data import (
    get_rooms_filters_data,
    get_cached_rooms_queryset,
)


@pytest.fixture
def request_factory():
    return RequestFactory()


@pytest.mark.django_db
class TestGetRoomsFiltersData:

    def test_return_only_hotel_rooms(
        self,
        request_factory,
        hotel,
        destination,
    ):
        another_hotel = hotel.__class__.objects.create(
            name="Another Hotel",
            slug="another-hotel",
            destination=destination,
            is_active=True,
        )

        room = Room.objects.create(
            name="Room 1",
            slug="room-1",
            hotel=hotel,
            is_available=True,
            price_per_night=100,
            capacity=2,
        )

        Room.objects.create(
            name="Another Room",
            slug="another-room",
            hotel=another_hotel,
            is_available=True,
            price_per_night=150,
            capacity=2,
        )

        request = request_factory.get("/rooms/")

        queryset, _, _, _ = get_rooms_filters_data(
            request=request,
            hotel=hotel,
        )

        assert list(queryset) == [room]

    def test_search_filter(
        self,
        request_factory,
        hotel,
    ):
        deluxe_room = Room.objects.create(
            name="Deluxe Room",
            slug="deluxe-room",
            hotel=hotel,
            is_available=True,
            price_per_night=200,
            capacity=2,
        )

        Room.objects.create(
            name="Econom Room",
            slug="econom-room",
            hotel=hotel,
            is_available=True,
            price_per_night=100,
            capacity=2,
        )

        request = request_factory.get(
            "/rooms/",
            {"search": "Deluxe"},
        )

        queryset, search_query, _, _ = get_rooms_filters_data(
            request=request,
            hotel=hotel,
        )

        assert list(queryset) == [deluxe_room]
        assert search_query == "Deluxe"

    def test_available_filter(
        self,
        request_factory,
        hotel,
    ):
        available_room = Room.objects.create(
            name="Available Room",
            slug="available-room",
            hotel=hotel,
            is_available=True,
            price_per_night=100,
            capacity=2,
        )

        Room.objects.create(
            name="Unavailable Room",
            slug="unavailable-room",
            hotel=hotel,
            is_available=False,
            price_per_night=100,
            capacity=2,
        )

        request = request_factory.get(
            "/rooms/",
            {"available": "true"},
        )

        queryset, _, available, _ = get_rooms_filters_data(
            request=request,
            hotel=hotel,
        )

        assert list(queryset) == [available_room]
        assert available == "true"

    def test_price_sorting_asc(
        self,
        request_factory,
        hotel,
    ):
        cheap_room = Room.objects.create(
            name="Cheap Room",
            slug="cheap-room",
            hotel=hotel,
            is_available=True,
            price_per_night=100,
            capacity=2,
        )

        expensive_room = Room.objects.create(
            name="Expensive Room",
            slug="expensive-room",
            hotel=hotel,
            is_available=True,
            price_per_night=300,
            capacity=2,
        )

        request = request_factory.get(
            "/rooms/",
            {"price": "asc"},
        )

        queryset, _, _, price = get_rooms_filters_data(
            request=request,
            hotel=hotel,
        )

        result = list(queryset)

        assert result[0] == cheap_room
        assert result[1] == expensive_room
        assert price == "asc"

    def test_price_sorting_desc(
        self,
        request_factory,
        hotel,
    ):
        cheap_room = Room.objects.create(
            name="Cheap Room",
            slug="cheap-room",
            hotel=hotel,
            is_available=True,
            price_per_night=100,
            capacity=2,
        )

        expensive_room = Room.objects.create(
            name="Expensive Room",
            slug="expensive-room",
            hotel=hotel,
            is_available=True,
            price_per_night=300,
            capacity=2,
        )

        request = request_factory.get(
            "/rooms/",
            {"price": "desc"},
        )

        queryset, _, _, price = get_rooms_filters_data(
            request=request,
            hotel=hotel,
        )

        result = list(queryset)

        assert result[0] == expensive_room
        assert result[1] == cheap_room
        assert price == "desc"


@pytest.mark.django_db
class TestGetCachedRoomsQueryset:

    def test_cache_miss(
        self,
        request_factory,
        room,
        hotel,
    ):
        cache.clear()

        request = request_factory.get("/rooms/")

        result = get_cached_rooms_queryset(
            request=request,
            hotel=hotel,
        )

        assert len(result) == 1
        assert result[0] == room

    def test_cache_hit(
        self,
        request_factory,
        room,
        hotel,
    ):
        cache.clear()

        request = request_factory.get("/rooms/")

        first_result = get_cached_rooms_queryset(
            request=request,
            hotel=hotel,
        )

        second_result = get_cached_rooms_queryset(
            request=request,
            hotel=hotel,
        )

        assert first_result == second_result
        assert first_result[0] == room

    def test_cache_with_filters(
        self,
        request_factory,
        hotel,
    ):
        available_room = Room.objects.create(
            name="Available Room",
            slug="available-room",
            hotel=hotel,
            is_available=True,
            price_per_night=100,
            capacity=2,
        )

        Room.objects.create(
            name="Unavailable Room",
            slug="unavailable-room",
            hotel=hotel,
            is_available=False,
            price_per_night=100,
            capacity=2,
        )

        request = request_factory.get(
            "/rooms/",
            {
                "available": "true",
            },
        )

        result = get_cached_rooms_queryset(
            request=request,
            hotel=hotel,
        )

        assert result == [available_room]
