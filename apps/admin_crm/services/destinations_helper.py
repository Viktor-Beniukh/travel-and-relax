from apps.admin_crm.services.get_pages_helper import get_filtered_page
from apps.destinations.models import Destination


def get_destinations_page(request):

    return get_filtered_page(
        request=request,
        model=Destination,
        select_related=("country",),
        search_fields=("name", "country__name"),
        filters_config={
            "is_active": {"field": "is_active", "type": "bool"},
            "is_popular": {"field": "is_popular", "type": "bool"},
            "country": {"field": "country_id", "type": "int"},
        },
        sort_map={
            "name_asc": "name",
            "name_desc": "-name",
            "created_asc": "created_at",
            "created_desc": "-created_at",
        },
        context_object_name="destinations",
        default_sort="name"
    )
