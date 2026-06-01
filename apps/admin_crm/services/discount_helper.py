from django.http import Http404

from apps.admin_crm.services.get_pages_helper import get_filtered_page
from apps.destinations.models import Room
from apps.pricing.models import RoomDiscount


def get_rooms():
    return (
        Room.objects.select_related(
            "hotel",
            "hotel__destination",
            "hotel__destination__country"
        )
        .only(
            "id",
            "name",
            "hotel__name",
            "hotel__destination__name",
            "hotel__destination__country__name"
        )
    )


def get_discounts_page(request):
    return get_filtered_page(
        request=request,
        model=RoomDiscount,
        select_related=(
            "room",
            "room__hotel",
            "room__hotel__destination"
        ),
        search_fields=(
            "name",
            "room__name",
            "room__hotel__name",
            "room__hotel__destination__name",
            "room__hotel__destination__country__name",
        ),
        filters_config={
            "is_active": {"field": "is_active", "type": "bool"},
            "room": {"field": "room_id", "type": "int"},
        },
        sort_map={
            "priority_desc": "-priority",
            "priority_asc": "priority",
            "date_from_desc": "-date_from",
            "date_from_asc": "date_from",
            "name_asc": "name",
            "name_desc": "-name",
            "created_desc": "-created_at",
        },
        context_object_name="discounts",
        default_sort="-priority"
    )


def get_discounts_context(request):
    return {
        **get_discounts_page(request=request),
        "rooms": get_rooms(),
    }


def get_discount_with_related(discount_id):
    try:
        discount = (
            RoomDiscount.objects
            .select_related(
                "room",
                "room__hotel",
                "room__hotel__destination",
                "room__hotel__destination__country"
            )
            .get(id=discount_id)
        )
    except RoomDiscount.DoesNotExist:
        raise Http404

    return discount
