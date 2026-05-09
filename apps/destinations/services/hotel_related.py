from django.db.models import Prefetch, Avg, Q, Count
from django.shortcuts import get_object_or_404

from apps.destinations.models import Hotel, HotelImage


def get_related_hotel(destination_slug: str, hotel_slug: str):
    hotel = get_object_or_404(
        Hotel.objects
        .select_related("destination", "destination__country")
        .prefetch_related(
            Prefetch(
                "images",
                queryset=HotelImage.objects.filter(is_main=True),
                to_attr="main_images"
            ),
            Prefetch(
                "images",
                queryset=HotelImage.objects.filter(is_main=False),
                to_attr="gallery_images"
            ),
            "amenities"
        )
        .annotate(
            average_rating=Avg(
                "hotel_reviews__rating",
                filter=Q(
                    hotel_reviews__is_published=True,
                    hotel_reviews__parent__isnull=True,
                    hotel_reviews__rating__isnull=False
                )
            ),
            total_reviews=Count(
                "hotel_reviews",
                filter=Q(
                    hotel_reviews__is_published=True,
                    hotel_reviews__parent__isnull=True,
                )
            )
        ),
        slug=hotel_slug,
        destination__slug=destination_slug,
        is_active=True
    )

    return hotel
