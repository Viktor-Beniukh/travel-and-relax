import pytest

from django.core.cache import cache
from django.http import Http404

from apps.destinations.services.room_related import (
    get_related_room,
    get_cached_related_room,
)


@pytest.mark.django_db
class TestGetRelatedRoom:

    def test_get_room_success(
        self,
        room,
        hotel,
        destination,
    ):
        result = get_related_room(
            destination_slug=destination.slug,
            hotel_slug=hotel.slug,
            room_slug=room.slug,
        )

        assert result == room

    def test_room_not_found(
            self,
            hotel,
            destination,
    ):
        with pytest.raises(Http404):
            get_related_room(
                destination_slug=destination.slug,
                hotel_slug=hotel.slug,
                room_slug="wrong",
            )

    def test_room_must_be_available(
            self,
            room,
            hotel,
            destination,
    ):
        room.is_available = False
        room.save()

        with pytest.raises(Http404):
            get_related_room(
                destination_slug=destination.slug,
                hotel_slug=hotel.slug,
                room_slug=room.slug,
            )

    def test_room_prefetch_main_images(
            self,
            room,
            hotel,
            destination,
    ):
        result = get_related_room(
            destination_slug=destination.slug,
            hotel_slug=hotel.slug,
            room_slug=room.slug,
        )

        assert hasattr(result, "main_images")
        assert hasattr(result, "gallery_images")

    def test_room_amenities_prefetch(
            self,
            room,
            hotel,
            destination,
    ):
        result = get_related_room(
            destination_slug=destination.slug,
            hotel_slug=hotel.slug,
            room_slug=room.slug,
        )

        assert hasattr(result, "amenities")

    def test_cache_miss(
            self,
            room,
            hotel,
            destination,
    ):
        cache.clear()

        result = get_cached_related_room(
            destination_slug=destination.slug,
            hotel_slug=hotel.slug,
            room_slug=room.slug,
        )

        assert result == room

    def test_cache_hit(
            self,
            room,
            hotel,
            destination,
    ):
        cache.clear()

        first = get_cached_related_room(
            destination_slug=destination.slug,
            hotel_slug=hotel.slug,
            room_slug=room.slug,
        )

        second = get_cached_related_room(
            destination_slug=destination.slug,
            hotel_slug=hotel.slug,
            room_slug=room.slug,
        )

        assert first == second

    def test_cache_raises_404_if_missing(
            self,
            destination,
            hotel,
    ):
        cache.clear()

        with pytest.raises(Http404):
            get_cached_related_room(
                destination_slug=destination.slug,
                hotel_slug=hotel.slug,
                room_slug="invalid",
            )
