import pytest

from django.core.cache import cache
from django.test import RequestFactory

from apps.destinations.models import (
    Destination,
    Hotel,
)

from apps.destinations.services.hotels_filter_data import (
    get_hotels_filters_data,
    get_cached_hotels_queryset,
)


@pytest.fixture
def request_factory():
    return RequestFactory()


@pytest.mark.django_db
class TestGetHotelsFiltersData:

    def test_return_only_active_hotels(
        self,
        request_factory,
        destination,
    ):
        active_hotel = Hotel.objects.create(
            name="Active Hotel",
            slug="active-hotel",
            destination=destination,
            is_active=True,
        )

        inactive_hotel = Hotel.objects.create(
            name="Inactive Hotel",
            slug="inactive-hotel",
            destination=destination,
            is_active=False,
        )

        request = request_factory.get("/hotels/")

        queryset, _ = get_hotels_filters_data(
            request=request,
            destination=destination,
        )

        assert active_hotel in queryset
        assert inactive_hotel not in queryset

    def test_return_only_destination_hotels(
        self,
        request_factory,
        country,
        destination,
    ):
        another_destination = Destination.objects.create(
            name="Kyiv",
            slug="kyiv",
            country=country,
            is_active=True,
        )

        hotel = Hotel.objects.create(
            name="Bukovel Hotel",
            slug="bukovel-hotel",
            destination=destination,
            is_active=True,
        )

        Hotel.objects.create(
            name="Kyiv Hotel",
            slug="kyiv-hotel",
            destination=another_destination,
            is_active=True,
        )

        request = request_factory.get("/hotels/")

        queryset, _ = get_hotels_filters_data(
            request=request,
            destination=destination,
        )

        assert list(queryset) == [hotel]

    def test_search_filter(
        self,
        request_factory,
        destination,
    ):
        bukovel_hotel = Hotel.objects.create(
            name="Bukovel Resort",
            slug="bukovel-resort",
            destination=destination,
            is_active=True,
        )

        Hotel.objects.create(
            name="Mountain Hotel",
            slug="mountain-hotel",
            destination=destination,
            is_active=True,
        )

        request = request_factory.get(
            "/hotels/",
            {"search": "Buk"},
        )

        queryset, search_query = get_hotels_filters_data(
            request=request,
            destination=destination,
        )

        assert list(queryset) == [bukovel_hotel]
        assert search_query == "Buk"

    def test_ordering_by_name(
        self,
        request_factory,
        destination,
    ):
        first_hotel = Hotel.objects.create(
            name="A Hotel",
            slug="a-hotel",
            destination=destination,
            is_active=True,
        )

        second_hotel = Hotel.objects.create(
            name="B Hotel",
            slug="b-hotel",
            destination=destination,
            is_active=True,
        )

        request = request_factory.get("/hotels/")

        queryset, _ = get_hotels_filters_data(
            request=request,
            destination=destination,
        )

        result = list(queryset)

        assert result[0] == first_hotel
        assert result[1] == second_hotel


@pytest.mark.django_db
class TestGetCachedHotelsQueryset:

    def test_cache_miss(
        self,
        request_factory,
        hotel,
        destination,
    ):
        cache.clear()

        request = request_factory.get("/hotels/")

        result = get_cached_hotels_queryset(
            request=request,
            destination=destination,
        )

        assert len(result) == 1
        assert result[0] == hotel

    def test_cache_hit(
        self,
        request_factory,
        hotel,
        destination,
    ):
        cache.clear()

        request = request_factory.get("/hotels/")

        first_result = get_cached_hotels_queryset(
            request=request,
            destination=destination,
        )

        second_result = get_cached_hotels_queryset(
            request=request,
            destination=destination,
        )

        assert first_result == second_result
        assert first_result[0] == hotel

    def test_cache_search_query(
        self,
        request_factory,
        destination,
    ):
        bukovel_hotel = Hotel.objects.create(
            name="Bukovel Resort",
            slug="bukovel-resort",
            destination=destination,
            is_active=True,
        )

        Hotel.objects.create(
            name="Mountain Hotel",
            slug="mountain-hotel",
            destination=destination,
            is_active=True,
        )

        request = request_factory.get(
            "/hotels/",
            {"search": "Buk"},
        )

        result = get_cached_hotels_queryset(
            request=request,
            destination=destination,
        )

        assert result == [bukovel_hotel]
