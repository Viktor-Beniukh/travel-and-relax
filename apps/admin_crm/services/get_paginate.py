from django.core.paginator import Paginator

from apps.admin_crm.constants import PAGE_SIZE


def paginate_queryset(request, queryset, per_page=PAGE_SIZE):
    page_number = request.GET.get("page", 1)
    paginator = Paginator(queryset, per_page)
    page_obj = paginator.get_page(page_number)

    return page_obj
