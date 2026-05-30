import logging

from django.core.cache import cache
from django.http import Http404

from apps.admin_crm.services.get_crm_cache_params import build_crm_cache_params
from apps.admin_crm.services.get_pages_helper import get_filtered_page
from apps.destinations.models import Hotel, Room
from apps.destinations.services.cache_service import CacheService, get_version

logger = logging.getLogger(__name__)


def get_hotels():
    version = get_version("crm_hotels_select")

    cache_key = CacheService.key(
        CacheService.CRM,
        "hotels_select",
        version
    )

    cached = cache.get(cache_key)

    if cached:
        return cached

    result = list(
        Hotel.objects.select_related(
            "destination",
            "destination__country"
        ).only(
            "id",
            "name",
            "destination__name",
            "destination__country__name"
        )
    )

    cache.set(cache_key, result, 600)

    return result


def get_rooms_page(request):
    version = get_version("crm_rooms")

    cache_key = CacheService.key(
        CacheService.CRM,
        "rooms",
        version,
        build_crm_cache_params(request=request)
    )

    cached = cache.get(cache_key)

    if cached:
        return cached

    context = get_filtered_page(
        request=request,
        model=Room,
        select_related=(
            "hotel",
            "hotel__destination"
        ),
        search_fields=(
            "name",
            "hotel__name",
            "hotel__destination__name",
            "hotel__destination__country__name",
        ),
        filters_config={
            "is_available": {"field": "is_available", "type": "bool"},
            "hotel": {"field": "hotel_id", "type": "int"},
        },
        sort_map={
            "name_asc": "name",
            "name_desc": "-name",
            "created_asc": "created_at",
            "created_desc": "-created_at",
        },
        context_object_name="rooms",
        default_sort="name"
    )

    cache.set(cache_key, context, 300)

    return context


def get_rooms_context(request):
    return {
        **get_rooms_page(request=request),
        "hotels": get_hotels(),
    }


def get_room_with_related(room_id):
    version = get_version(f"crm_room_detail:{room_id}")

    cache_key = CacheService.key(
        CacheService.CRM,
        "room_detail",
        version,
        room_id
    )

    cached = cache.get(cache_key)

    if cached:
        logger.info("CACHE HIT: %s", cache_key)
        return cached

    logger.info("CACHE MISS: %s", cache_key)

    try:
        room = (
            Room.objects
            .select_related(
                "hotel",
                "hotel__destination",
                "hotel__destination__country"
            )
            .prefetch_related("images", "amenities")
            .get(id=room_id)
        )
    except Room.DoesNotExist:
        raise Http404

    cache.set(cache_key, room, 600)

    return room
