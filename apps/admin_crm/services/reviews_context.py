import logging

from django.contrib.auth import get_user_model
from django.core.paginator import Paginator

from apps.main.models import Review

User = get_user_model()

logger = logging.getLogger(__name__)


def get_reviews_context(request):
    review_filter = request.GET.get("checked")
    published_filter = request.GET.get("published")
    sort = request.GET.get("sort")

    user_id = request.GET.get("user_id")
    try:
        user_id = int(user_id) if user_id else None
    except ValueError:
        logger.error(f"Invalid user_id provided: {user_id}")
        user_id = None

    page_number = request.GET.get("page", 1)

    reviews = Review.objects.select_related("user")

    if user_id:
        reviews = reviews.filter(user_id=user_id)

    FILTER_MAP = {
        "true": True,
        "false": False,
    }

    value = FILTER_MAP.get(review_filter)
    if value is not None:
        reviews = reviews.filter(is_checked=value)

    published_value = FILTER_MAP.get(published_filter)
    if published_value is not None:
        reviews = reviews.filter(is_published=published_value)

    users_with_reviews = (
        User.objects.filter(id__in=Review.objects.values_list("user_id", flat=True))
        .distinct()
        .order_by("first_name", "last_name")
        .only("id", "first_name", "last_name")
    )

    SORT_MAP = {
        "is_checked_desc": "-is_checked",
        "is_checked_asc": "is_checked",
        "is_published_desc": "-is_published",
        "is_published_asc": "is_published",
    }

    default_sort = "-is_checked"

    if sort in SORT_MAP:
        reviews = reviews.order_by(SORT_MAP[sort])
    elif default_sort:
        reviews = reviews.order_by(default_sort)

    paginator = Paginator(reviews, 3)
    page_obj = paginator.get_page(page_number)

    return {
        "page_obj": page_obj,
        "reviews": page_obj.object_list,
        "start_index": page_obj.start_index(),
        "selected_user_id": user_id,
        "review_filter": review_filter,
        "published_filter": published_filter,
        "users_with_reviews": users_with_reviews,
    }
