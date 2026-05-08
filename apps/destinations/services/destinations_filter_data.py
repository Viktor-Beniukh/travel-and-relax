from django.db.models import Q

from apps.destinations.models import Destination


def get_destinations_filters_data(request):
    search_query = request.GET.get("search", "").strip()
    country_id = request.GET.get("country")

    queryset = (
        Destination.objects.filter(is_active=True)
        .select_related("country")
    )

    if search_query:
        queryset = queryset.filter(
            Q(name__icontains=search_query) |
            Q(country__name__icontains=search_query)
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
