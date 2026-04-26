from django.core.paginator import Paginator
from django.db.models import Q

from apps.admin_crm.constants import PAGE_SIZE
from apps.destinations.models import Destination


def paginate_queryset(request, queryset, per_page=PAGE_SIZE):
    page_number = request.GET.get("page", 1)
    paginator = Paginator(queryset, per_page)
    page_obj = paginator.get_page(page_number)

    return page_obj


def get_destinations_page(request):
    qs = Destination.objects.select_related("country").all()

    # 🔍 SEARCH
    search = request.GET.get("search")
    if search:
        qs = qs.filter(
            Q(name__icontains=search) |
            Q(country__name__icontains=search)
        )

    # 🎯 FILTERS
    is_active = request.GET.get("is_active")
    if is_active in ["true", "false"]:
        qs = qs.filter(is_active=(is_active == "true"))

    is_popular = request.GET.get("is_popular")
    if is_popular in ["true", "false"]:
        qs = qs.filter(is_popular=(is_popular == "true"))

    # 🔃 SORTING
    sort = request.GET.get("sort")
    sort_map = {
        "name_asc": "name",
        "name_desc": "-name",
        "created_asc": "created_at",
        "created_desc": "-created_at",
    }

    if sort in sort_map:
        qs = qs.order_by(sort_map[sort])

    # 📄 PAGINATION
    page_obj = paginate_queryset(request=request, queryset=qs)

    return {
        "page_obj": page_obj,
        "destinations": page_obj.object_list,
        "start_index": page_obj.start_index(),
    }
