from apps.destinations.models import Destination
from apps.destinations.services.filter_helper import apply_search


def get_destinations_filters_data(request):
    search_query = request.GET.get("search", "").strip()
    country_id = request.GET.get("country")

    queryset = (
        Destination.objects.filter(is_active=True)
        .select_related("country")
    )

    queryset = apply_search(
        queryset=queryset,
        search_query=search_query,
        fields=["name", "country__name"]
    )

    if country_id:
        queryset = queryset.filter(
            country_id=country_id
        )

    queryset = queryset.order_by(
        "-is_popular",
        "name"
    )

    return queryset, search_query, country_id
