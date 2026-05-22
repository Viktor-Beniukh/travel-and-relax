import logging

from django.core.cache import cache
from django.db.models import Prefetch, Avg, Q, Count
from django.http import Http404
from django.shortcuts import get_object_or_404

from apps.destinations.models import Hotel, HotelImage
from apps.destinations.services.cache_service import CacheService, get_version

logger = logging.getLogger(__name__)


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


def get_cached_related_hotel(destination_slug: str, hotel_slug: str):
    hotel_id = (
        Hotel.objects
        .filter(
            slug=hotel_slug,
            destination__slug=destination_slug,
            is_active=True
        )
        .values_list("id", flat=True)
        .first()
    )

    if not hotel_id:
        raise Http404("Hotel does not exist")

    version = get_version(f"hotel_detail_version:{hotel_id}")

    cache_key = CacheService.key(
        CacheService.FRONTEND,
        "hotel_detail",
        version,
        hotel_id,
    )

    cached = cache.get(cache_key)

    if cached:
        logger.info("CACHE HIT: %s", cache_key)
        return cached

    logger.info("CACHE MISS: %s", cache_key)

    hotel = get_related_hotel(
        destination_slug=destination_slug,
        hotel_slug=hotel_slug
    )

    cache.set(cache_key, hotel, 600)

    return hotel
