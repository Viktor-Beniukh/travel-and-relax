from django.contrib.auth import get_user_model

from apps.admin_crm.services.get_pages_helper import get_filtered_page
from apps.payments.models import Payment

User = get_user_model()


def get_users():
    return (
        User.objects.filter(id__in=Payment.objects.values_list("booking__user_id", flat=True))
        .distinct()
        .order_by("first_name", "last_name")
        .only("id", "first_name", "last_name")
    )


def get_payments_page(request):
    return get_filtered_page(
        request=request,
        model=Payment,
        select_related=(
            "booking",
            "booking__user",
        ),
        search_fields=(
            "booking__id",
            "booking__user__username",
            "booking__user__email",
            "booking__email",
            "booking__full_name",
        ),
        filters_config={
            "user": {"field": "booking__user_id", "type": "int"},
            "status": {"field": "status", "type": "str"},
            "provider": {"field": "provider", "type": "str"},
        },
        sort_map={
            "created_desc": "-created_at",
            "created_asc": "created_at",

            "paid_desc": "-paid_at",
            "paid_asc": "paid_at",
        },
        context_object_name="payments",
        default_sort="-paid_at"
    )


def get_payments_context(request):
    return {
        **get_payments_page(request=request),
        "users": get_users(),
    }
