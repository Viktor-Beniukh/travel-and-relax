import logging

from django.core.cache import cache
from django.db.models import Prefetch
from django.http import Http404
from django.shortcuts import get_object_or_404

from apps.destinations.models import Room, RoomImage
from apps.destinations.services.cache_service import CacheService, get_version

logger = logging.getLogger(__name__)


def get_related_room(destination_slug: str, hotel_slug: str, room_slug: str):
    room = get_object_or_404(
        Room.objects.select_related(
            "hotel", "hotel__destination", "hotel__destination__country"
        ).prefetch_related(
            Prefetch(
                "images",
                queryset=RoomImage.objects.filter(is_main=True),
                to_attr="main_images"
            ),
            Prefetch(
                "images",
                queryset=RoomImage.objects.filter(is_main=False),
                to_attr="gallery_images"
            ),
            "amenities"
        ),
        slug=room_slug,
        hotel__slug=hotel_slug,
        hotel__destination__slug=destination_slug,
        hotel__is_active=True,
        is_available=True
    )

    return room


def get_cached_related_room(
    destination_slug: str, hotel_slug: str, room_slug: str
):
    room_id = (
        Room.objects
        .filter(
            slug=room_slug,
            hotel__slug=hotel_slug,
            hotel__destination__slug=destination_slug,
            hotel__is_active=True,
            is_available=True
        )
        .values_list("id", flat=True)
        .first()
    )

    if not room_id:
        raise Http404("Room does not exist")

    version = get_version(f"room_detail_version:{room_id}")

    cache_key = CacheService.key(
        CacheService.FRONTEND,
        "room_detail",
        version,
        room_id,
    )

    cached = cache.get(cache_key)

    if cached:
        logger.info("CACHE HIT: %s", cache_key)
        return cached

    logger.info("CACHE MISS: %s", cache_key)

    room = get_related_room(
        destination_slug=destination_slug,
        hotel_slug=hotel_slug,
        room_slug=room_slug
    )

    cache.set(cache_key, room, 600)

    return room
