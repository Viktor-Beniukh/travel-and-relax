from django.db.models import Q, Prefetch, Count

from apps.destinations.models import Hotel, HotelImage
from apps.destinations.services.filter_helper import apply_search


def get_hotels_filters_data(request, destination):
    search_query = request.GET.get("search", "").strip()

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

    queryset = apply_search(
        queryset=queryset,
        search_query=search_query,
        fields=["name"]
    )

    queryset = queryset.order_by("name")

    return queryset, search_query
