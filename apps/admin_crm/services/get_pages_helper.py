from django.db.models import Q

from apps.admin_crm.services.get_paginate import paginate_queryset


def get_filtered_page(
        request, *,
        model,
        select_related=None,
        search_fields=None,
        filters_config=None,
        sort_map=None,
        default_sort=None,
        context_object_name=None
):
    """Universal helper for filter, sorting and pagination"""
    qs = model.objects.all()

    if select_related:
        qs = qs.select_related(*select_related)

    # 🔍 SEARCH
    search = request.GET.get("search")
    if search and search_fields:
        q = Q()
        for field in search_fields:
            q |= Q(**{f"{field}__icontains": search})
        qs = qs.filter(q)

    # 🎯 FILTERS
    if filters_config:
        for param, config in filters_config.items():
            value = request.GET.get(param)
            if not value:
                continue

            field = config["field"]
            filter_type = config.get("type", "str")

            if filter_type == "bool":
                if value in ["true", "false"]:
                    qs = qs.filter(**{field: value == "true"})

            elif filter_type == "int":
                if value.isdigit():
                    qs = qs.filter(**{field: int(value)})

            elif filter_type == "str":
                qs = qs.filter(**{field: value})

    # 📝 REVIEW TYPE
    review_type = request.GET.get("review_type")

    if review_type == "reviews":
        qs = qs.filter(parent__isnull=True)

    elif review_type == "replies":
        qs = qs.filter(parent__isnull=False)

    # 🔃 SORTING
    sort = request.GET.get("sort")
    if sort_map and sort in sort_map:
        qs = qs.order_by(sort_map[sort])
    elif default_sort:
        qs = qs.order_by(default_sort)

    # 📄 PAGINATION
    page_obj = paginate_queryset(request=request, queryset=qs)

    context_key = context_object_name or model.__name__.lower() + "s"

    return {
        "page_obj": page_obj,
        context_key: page_obj.object_list,
        "start_index": page_obj.start_index(),
    }
