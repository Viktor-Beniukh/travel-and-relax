import logging

from django.core.cache import cache

from apps.destinations.models import Destination
from apps.destinations.helpers.filter_helper import apply_search
from apps.destinations.services.cache_service import (
    CacheService,
    get_version
)

logger = logging.getLogger(__name__)


def get_destinations_queryset(request):
    search_query = request.GET.get("search", "").strip()
    country_id = request.GET.get("country")

    queryset = Destination.objects.filter(is_active=True).select_related("country")

    queryset = apply_search(
        queryset=queryset,
        search_query=search_query,
        fields=["name", "country__name"]
    )

    if country_id:
        queryset = queryset.filter(country_id=country_id)

    return queryset.order_by("-is_popular", "name"), search_query, country_id


def get_cached_destinations_queryset(request):
    search_query = CacheService.normalize(request.GET.get("search", "").strip())
    country_id = CacheService.normalize(request.GET.get("country"))

    version = get_version("destinations_version")

    cache_key = CacheService.key(
        CacheService.FRONTEND,
        "destinations",
        version,
        search_query,
        country_id
    )

    cached = cache.get(cache_key)
    if cached:
        logger.info("CACHE HIT: %s", cache_key)
        return cached, search_query, country_id

    logger.info("CACHE MISS: %s", cache_key)

    queryset, search_query, country_id = get_destinations_queryset(request=request)

    result = list(queryset)
    cache.set(cache_key, result, 600)

    return result, search_query, country_id
