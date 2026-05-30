from apps.admin_crm.services.search_helper import get_search_query
from apps.destinations.models import Amenity


def get_amenities_context(request):
    return {
        "amenities": Amenity.objects.all(),
        "amenity_query": get_search_query(request=request),
    }
