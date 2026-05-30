from apps.destinations.models import Amenity


def get_amenities_context(request):
    return {
        "amenities": Amenity.objects.all(),
        "amenity_query": request.GET.get("amenity_search", ""),
    }
