import logging

from django.core.cache import cache
from django.http import Http404

from apps.admin_crm.services.get_crm_cache_params import build_crm_cache_params
from apps.admin_crm.services.get_pages_helper import get_filtered_page
from apps.destinations.models import Hotel, Destination
from apps.destinations.services.cache_service import CacheService, get_version

logger = logging.getLogger(__name__)


def get_destinations():
    version = get_version("crm_destinations_select")

    cache_key = CacheService.key(
        CacheService.CRM,
        "destinations_select",
        version
    )

    cached = cache.get(cache_key)

    if cached:
        return cached

    result = list(
        Destination.objects.select_related("country")
        .only("id", "name", "country__name")
    )

    cache.set(cache_key, result, 600)

    return result


def get_hotels_page(request):
    version = get_version("crm_hotels")

    cache_key = CacheService.key(
        CacheService.CRM,
        "hotels",
        version,
        build_crm_cache_params(request=request)
    )

    cached = cache.get(cache_key)

    if cached:
        return cached

    context = get_filtered_page(
        request=request,
        model=Hotel,
        select_related=("destination", "destination__country"),
        search_fields=(
            "name",
            "destination__name",
            "destination__country__name"
        ),
        filters_config={
            "is_active": {"field": "is_active", "type": "bool"},
            "destination": {"field": "destination_id", "type": "int"},
        },
        sort_map={
            "name_asc": "name",
            "name_desc": "-name",
            "created_asc": "created_at",
            "created_desc": "-created_at",
        },
        context_object_name="hotels",
        default_sort="name"
    )

    cache.set(cache_key, context, 300)

    return context


def get_hotels_context(request):
    return {
        **get_hotels_page(request=request),
        "destinations": get_destinations(),
    }


def get_hotel_with_related(hotel_id):
    version = get_version(f"crm_hotel_detail:{hotel_id}")

    cache_key = CacheService.key(
        CacheService.CRM,
        "hotel_detail",
        version,
        hotel_id
    )

    cached = cache.get(cache_key)

    if cached:
        logger.info("CACHE HIT: %s", cache_key)
        return cached

    logger.info("CACHE MISS: %s", cache_key)

    try:
        hotel = (
            Hotel.objects
            .select_related(
                "destination",
                "destination__country"
            )
            .prefetch_related(
                "images",
                "amenities"
            )
            .get(id=hotel_id)
        )
    except Hotel.DoesNotExist:
        raise Http404

    cache.set(cache_key, hotel, 600)

    return hotel
