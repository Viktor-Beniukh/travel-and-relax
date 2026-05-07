from apps.reviews.models import HotelReview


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
