from django.db.models import Q, Prefetch, Count

from apps.destinations.models import Hotel, HotelImage


def get_hotels_filters_data(request, destination):
    search_query = request.GET.get("search", "").strip()
    destination_id = request.GET.get("destination")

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

    if search_query:
        queryset = queryset.filter(Q(name__icontains=search_query))

    if destination_id:
        queryset = queryset.filter(destination_id=destination_id)

    queryset = queryset.order_by("name")

    return queryset, search_query, destination_id
