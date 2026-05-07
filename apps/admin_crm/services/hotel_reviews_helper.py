from django.contrib.auth import get_user_model

from apps.admin_crm.services.get_pages_helper import get_filtered_page
from apps.destinations.models import Hotel
from apps.reviews.models import HotelReview

User = get_user_model()


def get_users():
    return (
        User.objects.filter(
            id__in=HotelReview.objects.filter(
                parent__isnull=True
            ).values_list("user_id", flat=True)
        )
        .distinct()
        .order_by("first_name", "last_name")
        .only("id", "first_name", "last_name")
    )


def get_hotels():
    return (
        Hotel.objects.select_related(
            "destination",
            "destination__country"
        )
        .only(
            "id",
            "name",
            "destination__name",
            "destination__country__name"
        )
    )


def get_hotel_reviews():
    reviews = (
        HotelReview.objects
        .select_related(
            "user",
            "user__profile",
            "hotel",
            "parent",
        )
        .order_by("-created_at")
    )
    return reviews


def get_hotel_reviews_page(request):
    return get_filtered_page(
        request=request,
        model=HotelReview,
        select_related=(
            "user",
            "user__profile",
            "hotel",
            "hotel__destination",
            "hotel__destination__country",
            "parent",
        ),
        search_fields=(
            "user__username",
            "user__email",
        ),
        filters_config={
            "is_published": {"field": "is_published", "type": "bool"},
            "hotel": {"field": "hotel_id", "type": "int"},
            "user": {"field": "user_id", "type": "int"},
        },
        sort_map={
            "created_asc": "created_at",
            "created_desc": "-created_at",
        },
        context_object_name="reviews",
        default_sort="-created_at"
    )


def get_hotel_reviews_context(request):
    return {
        **get_hotel_reviews_page(request=request),
        "users": get_users(),
        "hotels": get_hotels(),
    }
