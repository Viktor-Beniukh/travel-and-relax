from django.db.models import Prefetch
from django.shortcuts import get_object_or_404

from apps.destinations.models import Room, RoomImage


def get_related_room(destination_slug: str, hotel_slug: str, room_slug: str):
    room = get_object_or_404(
        Room.objects.select_related(
            "hotel", "hotel__destination", "hotel__destination__country"
        ).prefetch_related(
            Prefetch(
                "images",
                queryset=RoomImage.objects.filter(is_main=True),
                to_attr="main_images"
            ),
            Prefetch(
                "images",
                queryset=RoomImage.objects.filter(is_main=False),
                to_attr="gallery_images"
            ),
            "amenities"
        ),
        slug=room_slug,
        hotel__slug=hotel_slug,
        hotel__destination__slug=destination_slug,
        hotel__is_active=True,
        is_available=True
    )

    return room
