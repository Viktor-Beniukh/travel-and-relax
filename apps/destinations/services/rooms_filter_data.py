from django.db.models import Q, Prefetch

from apps.destinations.models import Room, RoomImage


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

    if search_query:
        queryset = queryset.filter(Q(name__icontains=search_query))

    # available filter
    if available == "available":
        queryset = queryset.filter(is_available=True)

    elif available == "unavailable":
        queryset = queryset.filter(is_available=False)

    # price sorting
    if price == "asc":
        queryset = queryset.order_by("price_per_night")

    elif price == "desc":
        queryset = queryset.order_by("-price_per_night")

    else:
        queryset = queryset.order_by("id")

    return queryset, search_query, available, price
