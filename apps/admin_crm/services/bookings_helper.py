from django.contrib.auth import get_user_model

from apps.admin_crm.services.get_pages_helper import get_filtered_page
from apps.booking.models import Booking
from apps.destinations.models import Room

User = get_user_model()


def get_users():
    return (
        User.objects.filter(id__in=Booking.objects.values_list("user_id", flat=True))
        .distinct()
        .order_by("first_name", "last_name")
        .only("id", "first_name", "last_name")
    )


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


def get_bookings_page(request):
    return get_filtered_page(
        request=request,
        model=Booking,
        select_related=(
            "user",
            "room",
            "room__hotel",
            "room__hotel__destination"
        ),
        search_fields=(
            "user__username",
            "user__email",
            "email",
            "full_name",
            "phone",
            "room__name",
            "room__hotel__name",
            "room__hotel__destination__name",
            "room__hotel__destination__country__name",
        ),
        filters_config={
            "user": {"field": "user_id", "type": "int"},
            "room": {"field": "room_id", "type": "int"},
            "status": {"field": "status", "type": "str"},
        },
        sort_map={
            "created_desc": "-created_at",
            "created_asc": "created_at",

            "check_in_asc": "check_in",
            "check_in_desc": "-check_in",

            "check_out_asc": "check_out",
            "check_out_desc": "-check_out",

            "price_desc": "-total_price",
            "price_asc": "total_price",

            "guests_desc": "-guests_count",
            "guests_asc": "guests_count",
        },
        context_object_name="bookings",
        default_sort="check_in"
    )


def get_bookings_context(request):
    return {
        **get_bookings_page(request=request),
        "users": get_users(),
        "rooms": get_rooms(),
    }
