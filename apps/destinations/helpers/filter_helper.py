from django.db.models import Q


def apply_search(queryset, search_query, fields: list[str]):
    """
    Universal icontains search helper.
    """

    if not search_query:
        return queryset

    query = Q()

    for field in fields:
        query |= Q(**{f"{field}__icontains": search_query})

    return queryset.filter(query)


def apply_ordering(queryset, ordering_param, ordering_map, default_ordering):
    """
    Applies ordering from mapping.
    """

    ordering = ordering_map.get(ordering_param, default_ordering)

    return queryset.order_by(*ordering)


def apply_boolean_filter(queryset, value, field_name):
    """
    available -> True
    unavailable -> False
    """

    mapping = {
        "available": True,
        "true": True,
        "1": True,
        "unavailable": False,
        "false": False,
        "0": False,
    }

    if value in mapping:
        queryset = queryset.filter(
            **{field_name: mapping[value]}
        )

    return queryset
