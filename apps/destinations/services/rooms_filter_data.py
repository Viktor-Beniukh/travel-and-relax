import hashlib
import logging

from django.core.cache import cache
from django.db.models import Prefetch

from apps.destinations.models import Room, RoomImage
from apps.destinations.helpers.filter_helper import (
    apply_search,
    apply_ordering,
    apply_boolean_filter
)
from apps.destinations.services.cache_service import CacheService, get_version

logger = logging.getLogger(__name__)


def get_rooms_filters_data(request, hotel):
    search_query = request.GET.get("search", "").strip()
    available = request.GET.get("available")
    price = request.GET.get("price")

    queryset = (
        Room.objects.filter(hotel=hotel)
        .prefetch_related(
            Prefetch(
                "images",
                queryset=RoomImage.objects.filter(is_main=True),
                to_attr="main_images"
            )
        )
    )

    queryset = apply_search(
        queryset=queryset,
        search_query=search_query,
        fields=["name"]
    )

    # available filter
    queryset = apply_boolean_filter(
        queryset=queryset,
        value=available,
        field_name="is_available"
    )

    # price sorting
    queryset = apply_ordering(
        queryset=queryset,
        ordering_param=price,
        ordering_map={
            "asc": ["price_per_night"],
            "desc": ["-price_per_night"],
        },
        default_ordering=["id"]
    )

    return queryset, search_query, available, price


def get_cached_rooms_queryset(request, hotel) -> list[Room]:
    """
    Returns evaluated list of rooms (cached)
    """
    search_query = CacheService.normalize(
        request.GET.get("search", "").strip()
    )
    available = CacheService.normalize(request.GET.get("available"))
    price = CacheService.normalize(request.GET.get("price"))

    version = get_version(f"rooms_version:{hotel.id}")

    cache_key = CacheService.key(
        CacheService.FRONTEND,
        "rooms",
        version,
        hotel.id,
        hashlib.md5(f"{search_query}:{available}:{price}".encode()).hexdigest()
    )

    cached = cache.get(cache_key)

    if cached:
        logger.info("CACHE HIT: %s", cache_key)
        return cached

    logger.info("CACHE MISS: %s", cache_key)

    queryset, search_query, available, price = get_rooms_filters_data(
        request=request,
        hotel=hotel
    )

    result = list(queryset)

    cache.set(cache_key, result, 600)

    return result
