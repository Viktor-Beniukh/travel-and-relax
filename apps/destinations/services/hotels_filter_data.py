import hashlib
import logging

from django.core.cache import cache
from django.db.models import Q, Prefetch, Count

from apps.destinations.models import Hotel, HotelImage
from apps.destinations.helpers.filter_helper import apply_search
from apps.destinations.services.cache_service import CacheService, get_version

logger = logging.getLogger(__name__)


def get_hotels_filters_data(request, destination):
    search_query = request.GET.get("search", "").strip()

    queryset = (
        Hotel.objects.filter(is_active=True, destination=destination)
        .select_related("destination", "destination__country")
        .prefetch_related(
            Prefetch(
                "images",
                queryset=HotelImage.objects.filter(is_main=True),
                to_attr="main_images"
            )
        )
        .annotate(
            likes_count=Count("reactions", filter=Q(reactions__is_like=True)),
            dislikes_count=Count("reactions", filter=Q(reactions__is_like=False)),
        )
    )

    queryset = apply_search(
        queryset=queryset,
        search_query=search_query,
        fields=["name"]
    )

    queryset = queryset.order_by("name")

    return queryset, search_query


def get_cached_hotels_queryset(request, destination):
    search_query = CacheService.normalize(
        request.GET.get("search", "").strip()
    )

    version = get_version(f"hotels_version:{destination.id}")

    cache_key = CacheService.key(
        CacheService.FRONTEND,
        "hotels",
        version,
        destination.id,
        hashlib.md5(f"{search_query}".encode()).hexdigest()
    )

    cached = cache.get(cache_key)

    if cached:
        logger.info("CACHE HIT: %s", cache_key)
        return cached

    logger.info("CACHE MISS: %s", cache_key)

    queryset, search_query = get_hotels_filters_data(
        request=request,
        destination=destination
    )

    result = list(queryset)

    cache.set(cache_key, result, 600)

    return result
