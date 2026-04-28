from apps.admin_crm.services.get_pages_helper import get_filtered_page
from apps.destinations.models import Hotel, Destination


def get_destinations():
    return (
        Destination.objects.select_related("country")
        .only("id", "name", "country__name")
    )


def get_hotels_page(request):
    return get_filtered_page(
        request=request,
        model=Hotel,
        select_related=("destination", "destination__country"),
        search_fields=(
            "name",
            "destination__name",
            "destination__country__name"
        ),
        filters_config={
            "is_active": {"field": "is_active", "type": "bool"},
            "destination": {"field": "destination_id", "type": "int"},
        },
        sort_map={
            "name_asc": "name",
            "name_desc": "-name",
            "created_asc": "created_at",
            "created_desc": "-created_at",
        },
        context_object_name="hotels",
        default_sort="name"
    )


def get_hotels_context(request):
    return {
        **get_hotels_page(request=request),
        "destinations": get_destinations(),
    }


def get_hotel_with_related(hotel_id):
    return (
        Hotel.objects
        .select_related("destination", "destination__country")
        .prefetch_related("images", "amenities")
        .get(id=hotel_id)
    )
