from django.db.models import Prefetch

from apps.destinations.models import Room, RoomImage
from apps.destinations.services.filter_helper import (
    apply_search,
    apply_ordering,
    apply_boolean_filter
)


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
