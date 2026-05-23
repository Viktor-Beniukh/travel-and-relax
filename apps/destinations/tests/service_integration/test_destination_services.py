import pytest

from django.core.cache import cache
from django.test import RequestFactory

from apps.destinations.models import Destination

from apps.destinations.services.destinations_filter_data import (
    get_destinations_queryset,
    get_cached_destinations_queryset
)


@pytest.fixture
def request_factory():
    return RequestFactory()


@pytest.mark.django_db
class TestGetDestinationsQueryset:

    def test_return_only_active_destinations(
        self,
        request_factory,
        country,
    ):
        active_destination = Destination.objects.create(
            name="Bukovel",
            slug="bukovel",
            country=country,
            is_active=True,
        )

        inactive_destination = Destination.objects.create(
            name="Inactive",
            slug="inactive",
            country=country,
            is_active=False,
        )

        request = request_factory.get("/destinations/")

        queryset, _, _ = get_destinations_queryset(request)

        assert active_destination in queryset
        assert inactive_destination not in queryset

    def test_filter_by_search_query(
        self,
        request_factory,
        country,
    ):
        bukovel = Destination.objects.create(
            name="Bukovel",
            slug="bukovel",
            country=country,
            is_active=True,
        )

        Destination.objects.create(
            name="Kyiv",
            slug="kyiv",
            country=country,
            is_active=True,
        )

        request = request_factory.get(
            "/destinations/",
            {"search": "Buko"},
        )

        queryset, search_query, _ = get_destinations_queryset(request)

        assert list(queryset) == [bukovel]
        assert search_query == "Buko"

    def test_filter_by_country(
        self,
        request_factory,
        country,
    ):
        another_country = country.__class__.objects.create(
            name="Poland",
            slug="poland",
            code="PL",
        )

        ukraine_destination = Destination.objects.create(
            name="Bukovel",
            slug="bukovel",
            country=country,
            is_active=True,
        )

        Destination.objects.create(
            name="Zakopane",
            slug="zakopane",
            country=another_country,
            is_active=True,
        )

        request = request_factory.get(
            "/destinations/",
            {"country": country.id},
        )

        queryset, _, country_id = get_destinations_queryset(request)

        assert list(queryset) == [ukraine_destination]
        assert country_id == str(country.id)

    def test_ordering_by_popular_and_name(
        self,
        request_factory,
        country,
    ):
        popular_destination = Destination.objects.create(
            name="Bukovel",
            slug="bukovel",
            country=country,
            is_active=True,
            is_popular=True,
        )

        regular_destination = Destination.objects.create(
            name="Kyiv",
            slug="kyiv",
            country=country,
            is_active=True,
            is_popular=False,
        )

        request = request_factory.get("/destinations/")

        queryset, _, _ = get_destinations_queryset(request)

        result = list(queryset)

        assert result[0] == popular_destination
        assert result[1] == regular_destination


@pytest.mark.django_db
class TestGetCachedDestinationsQueryset:

    def test_cache_miss_create_cache(
        self,
        request_factory,
        destination,
    ):
        cache.clear()

        request = request_factory.get("/destinations/")

        result = get_cached_destinations_queryset(request)

        assert len(result) == 1
        assert result[0] == destination

    def test_cache_hit_return_cached_data(
        self,
        request_factory,
        destination,
    ):
        cache.clear()

        request = request_factory.get("/destinations/")

        first_result = get_cached_destinations_queryset(request)
        second_result = get_cached_destinations_queryset(request)

        assert first_result == second_result
        assert first_result[0] == destination

    def test_cache_with_search_query(
        self,
        request_factory,
        country,
    ):
        bukovel = Destination.objects.create(
            name="Bukovel",
            slug="bukovel",
            country=country,
            is_active=True,
        )

        Destination.objects.create(
            name="Kyiv",
            slug="kyiv",
            country=country,
            is_active=True,
        )

        request = request_factory.get(
            "/destinations/",
            {"search": "buk"},
        )

        result = get_cached_destinations_queryset(request)

        assert result == [bukovel]
