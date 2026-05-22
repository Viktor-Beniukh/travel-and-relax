import logging

from django.core.cache import cache

from apps.admin_crm.services.get_crm_cache_params import build_crm_cache_params
from apps.admin_crm.services.get_pages_helper import get_filtered_page
from apps.destinations.models import Destination
from apps.destinations.services.cache_service import CacheService, get_version

logger = logging.getLogger(__name__)


def get_destinations_page(request):
    version = get_version("crm_destinations")

    cache_key = CacheService.key(
        CacheService.CRM,
        "destinations",
        version,
        build_crm_cache_params(request=request)
    )

    cached = cache.get(cache_key)

    if cached:
        return cached

    context = get_filtered_page(
        request=request,
        model=Destination,
        select_related=("country",),
        search_fields=("name", "country__name"),
        filters_config={
            "is_active": {"field": "is_active", "type": "bool"},
            "is_popular": {"field": "is_popular", "type": "bool"},
            "country": {"field": "country_id", "type": "int"},
        },
        sort_map={
            "name_asc": "name",
            "name_desc": "-name",
            "created_asc": "created_at",
            "created_desc": "-created_at",
        },
        context_object_name="destinations",
        default_sort="name"
    )

    cache.set(cache_key, context, 300)

    return context


def get_cached_destination(destination_id: int):
    version = get_version(f"crm_destination_detail:{destination_id}")

    cache_key = CacheService.key(
        CacheService.CRM,
        "destination_detail",
        version,
        destination_id
    )

    cached = cache.get(cache_key)

    if cached:
        logger.info("CACHE HIT: %s", cache_key)
        return cached

    logger.info("CACHE MISS: %s", cache_key)

    destination = (
        Destination.objects
        .select_related("country")
        .get(pk=destination_id)
    )

    cache.set(cache_key, destination, 600)

    return destination
