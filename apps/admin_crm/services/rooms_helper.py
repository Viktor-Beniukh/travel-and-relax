from apps.admin_crm.services.get_pages_helper import get_filtered_page
from apps.destinations.models import Hotel, Room


def get_hotels():
    return (
        Hotel.objects.select_related("destination", "destination__country")
        .only("id", "name", "destination__name", "destination__country__name")
    )


def get_rooms_page(request):
    return get_filtered_page(
        request=request,
        model=Room,
        select_related=(
            "hotel",
            "hotel__destination",
            "hotel__destination__name",
            "hotel__destination__country"
        ),
        search_fields=(
            "name",
            "hotel__name",
            "hotel__destination__name",
            "hotel__destination__country__name",
        ),
        filters_config={
            "is_active": {"field": "is_active", "type": "bool"},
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


def get_rooms_context(request):
    return {
        **get_rooms_page(request=request),
        "hotels": get_hotels(),
    }


def get_room_with_related(room_id):
    return (
        Room.objects
        .select_related(
            "hotel",
            "hotel__destination",
            "hotel__destination__country"
        )
        .prefetch_related("images", "amenities")
        .get(id=room_id)
    )
