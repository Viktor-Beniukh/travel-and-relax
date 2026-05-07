from django.db.models import Prefetch, F
from django.shortcuts import get_object_or_404

from apps.booking.services.get_booked_ranges import get_booked_ranges
from apps.destinations.models import Destination, Hotel, HotelImage, Room, RoomImage
from apps.main.services.htmx_utils import render_with_htmx
from apps.pricing.services.get_prices import get_currency_symbol
from apps.reviews.models import HotelReview


def get_all_destinations_view(request):
    destinations = (
        Destination.objects.filter(is_active=True)
        .select_related("country")
        .order_by("-is_popular")
    )

    context = {
        "title": "Travel & Relax - All Destinations",
        "destinations": destinations,
        "page_name": "Destinations"
    }
    return render_with_htmx(
        request=request,
        template_name="apps/destinations/destination_list.html",
        context=context
    )


def get_destination_detail_view(request, destination_slug: str):
    destination = get_object_or_404(Destination, slug=destination_slug)
    hotels = (
        Hotel.objects.filter(is_active=True, destination=destination)
        .select_related("destination", "destination__country")
        .prefetch_related(
            Prefetch(
                "images",
                queryset=HotelImage.objects.filter(is_main=True),
                to_attr="main_images"
            )
        )
    )

    context = {
        "title": f"Travel & Relax - {destination.name}",
        "destination": destination,
        "hotels": hotels,
        "page_name": "Destination Detail"
    }
    return render_with_htmx(
        request=request,
        template_name="apps/destinations/destination_detail.html",
        context=context
    )


def get_hotel_detail_view(request, destination_slug: str, hotel_slug: str):
    hotel = get_object_or_404(
        Hotel.objects.select_related("destination", "destination__country")
        .prefetch_related(
            # all hotel images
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

            # rooms + its images
            Prefetch(
                "rooms",
                queryset=Room.objects.prefetch_related(
                    Prefetch(
                        "images",
                        queryset=RoomImage.objects.filter(is_main=True),
                        to_attr="main_images"
                    )
                )
            ),
            "amenities"
        ),
        slug=hotel_slug,
        destination__slug=destination_slug,
        is_active=True
    )

    reviews = (
        HotelReview.objects
        .filter(
            hotel=hotel,
            is_published=True,
            parent__isnull=True,
        )
        .select_related("user", "user__profile")
        .prefetch_related(
            Prefetch(
                "hotelreview_set",
                queryset=HotelReview.objects.filter(
                    is_published=True
                ).select_related("user", "user__profile")
            )
        )
    )

    context = {
        "title": f"Travel & Relax - {hotel.name}",
        "hotel": hotel,
        "rooms": hotel.rooms.all(),
        "currency": get_currency_symbol(),
        "reviews": reviews,
        "page_name": "Hotel Detail"
    }

    return render_with_htmx(
        request=request,
        template_name="apps/destinations/hotel_detail.html",
        context=context
    )


def get_room_detail_view(request, destination_slug: str, hotel_slug: str, room_slug: str):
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

    # increment views_count (IMPORTANT)
    Room.objects.filter(pk=room.pk).update(
        views_count=F("views_count") + 1
    )
    room.refresh_from_db()  # to display actual value

    booked_ranges = get_booked_ranges(room=room, as_json=True)

    context = {
        "title": f"Travel & Relax - {room.name}",
        "room": room,
        "hotel": room.hotel,
        "booked_ranges": booked_ranges,
        "currency": get_currency_symbol(),
        "page_name": "Room Detail"
    }

    return render_with_htmx(
        request=request,
        template_name="apps/destinations/room_detail.html",
        context=context
    )
