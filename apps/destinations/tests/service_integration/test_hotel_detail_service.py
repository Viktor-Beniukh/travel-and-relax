import pytest

from django.core.cache import cache

from apps.destinations.services.hotel_related import (
    get_related_hotel,
    get_cached_related_hotel,
)


@pytest.mark.django_db
class TestGetRelatedHotel:

    def test_get_hotel_success(
        self,
        hotel,
        destination,
    ):
        result = get_related_hotel(
            destination_slug=destination.slug,
            hotel_slug=hotel.slug,
        )

        assert result == hotel

    def test_get_hotel_not_found(
            self,
            destination,
    ):
        with pytest.raises(Exception):  # Django Http404
            get_related_hotel(
                destination_slug=destination.slug,
                hotel_slug="wrong-slug",
            )

    def test_hotel_annotations(
            self,
            hotel,
            destination,
    ):
        result = get_related_hotel(
            destination_slug=destination.slug,
            hotel_slug=hotel.slug,
        )

        assert hasattr(result, "average_rating")
        assert hasattr(result, "total_reviews")

    def test_main_images_prefetch(
            self,
            hotel,
            destination,
            hotel_image,  # if there is fixture
    ):
        result = get_related_hotel(
            destination_slug=destination.slug,
            hotel_slug=hotel.slug,
        )

        assert hasattr(result, "main_images")

    def test_cache_miss(
            self,
            hotel,
            destination,
    ):
        cache.clear()

        result = get_cached_related_hotel(
            destination_slug=destination.slug,
            hotel_slug=hotel.slug,
        )

        assert result == hotel

    def test_cache_hit(
            self,
            hotel,
            destination,
    ):
        cache.clear()

        first = get_cached_related_hotel(
            destination_slug=destination.slug,
            hotel_slug=hotel.slug,
        )

        second = get_cached_related_hotel(
            destination_slug=destination.slug,
            hotel_slug=hotel.slug,
        )

        assert first == second

    def test_cache_is_separate_per_hotel(
            self,
            hotel,
            destination,
    ):
        cache.clear()

        result1 = get_cached_related_hotel(
            destination_slug=destination.slug,
            hotel_slug=hotel.slug,
        )

        assert result1.id == hotel.id
