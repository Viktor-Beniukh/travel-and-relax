from django.core.paginator import Paginator

from apps.admin_crm.constants import PAGE_SIZE
from apps.destinations.models import Destination


def paginate_queryset(request, queryset, per_page=PAGE_SIZE):
    page_number = request.GET.get("page", 1)
    paginator = Paginator(queryset, per_page)
    page_obj = paginator.get_page(page_number)

    return page_obj


def get_destinations_page(request):
    qs = Destination.objects.select_related("country").all()

    page_obj = paginate_queryset(request=request, queryset=qs)

    return {
        "page_obj": page_obj,
        "destinations": page_obj.object_list,
        "start_index": page_obj.start_index(),
    }
