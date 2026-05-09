from django.core.paginator import Paginator
from django.db.models import Prefetch, F, Avg, Count, Q
from django.shortcuts import get_object_or_404, render
from django.urls import reverse

from apps.booking.services.get_booked_ranges import get_booked_ranges
from apps.destinations.models import Destination, Hotel, HotelImage, Room, RoomImage, Country
from apps.destinations.services.destinations_filter_data import get_destinations_filters_data
from apps.destinations.services.hotels_filter_data import get_hotels_filters_data
from apps.main.services.htmx_utils import render_with_htmx
from apps.pricing.services.get_prices import get_currency_symbol


def get_all_destinations_view(request):
    _, search_query, country_id = (
        get_destinations_filters_data(request=request)
    )

    context = {
        "title": "Travel & Relax - All Destinations",
        "page_name": "Destinations",

        # filters state
        "search_query": search_query,
        "selected_country": country_id,

        # filter options
        "countries": Country.objects.order_by("name"),
    }

    return render_with_htmx(
        request=request,
        template_name="apps/destinations/destination_list.html",
        context=context
    )


def get_block_destinations_view(request):
    destinations_queryset, _, _ = (
        get_destinations_filters_data(request=request)
    )

    paginator = Paginator(destinations_queryset, 3)

    page_number = request.GET.get("page")

    page = paginator.get_page(page_number)

    context = {
        "destinations": page.object_list,
        "page": page,

        # load more
        "hx_url": reverse(
            "destinations:destinations_block"
        ),
        "load_more_id": "destinations-load-more",
        "spinner_id": "destinations-spinner",
        "button_text": "Show more places"
    }
    return render(
        request=request,
        template_name="apps/destinations/includes/destination_block.html",
        context=context
    )


def get_destination_detail_view(request, destination_slug: str):
    destination = get_object_or_404(Destination, slug=destination_slug)

    _, search_query, destination_id = (
        get_hotels_filters_data(request=request, destination=destination)
    )

    context = {
        "title": f"Travel & Relax - {destination.name}",
        "destination": destination,
        "page_name": "Destination Detail",

        # filters state
        "search_query": search_query,
        "selected_destination": destination_id,

        # filter options
        "destinations": (
            Destination.objects.select_related("country")
            .order_by("name")
        ),
    }
    return render_with_htmx(
        request=request,
        template_name="apps/destinations/destination_detail.html",
        context=context
    )


def get_destination_hotels_view(request, destination_id: int):
    destination = get_object_or_404(Destination, id=destination_id)

    hotels_queryset, _, _ = (
        get_hotels_filters_data(request=request, destination=destination)
    )

    paginator = Paginator(hotels_queryset, 3)

    page_number = request.GET.get("page")

    page = paginator.get_page(page_number)

    context = {
        "destination": destination,
        "hotels": page.object_list,
        "page": page,

        # load more
        "hx_url": reverse(
            "destinations:hotels_block",
            args=[destination.id]
        ),
        "load_more_id": "hotels-load-more",
        "spinner_id": "hotels-spinner",
        "button_text": "Show more hotels"
    }

    return render(
        request=request,
        template_name="apps/destinations/includes/hotels_block.html",
        context=context
    )


def get_hotel_detail_view(request, destination_slug: str, hotel_slug: str):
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

    context = {
        "title": f"Travel & Relax - {hotel.name}",
        "hotel": hotel,
        "currency": get_currency_symbol(),
        "page_name": "Hotel Detail"
    }

    return render_with_htmx(
        request=request,
        template_name="apps/destinations/hotel_detail.html",
        context=context
    )


def get_hotel_rooms_view(request, hotel_id: int):
    hotel = get_object_or_404(Hotel, id=hotel_id)

    rooms_queryset = (
        Room.objects
        .filter(
            hotel=hotel,
            is_available=True
        )
        .prefetch_related(
            Prefetch(
                "images",
                queryset=RoomImage.objects.filter(is_main=True),
                to_attr="main_images"
            )
        )
        .order_by("price_per_night")
    )

    paginator = Paginator(rooms_queryset, 3)

    page_number = request.GET.get("page")

    page = paginator.get_page(page_number)

    context = {
        "hotel": hotel,
        "rooms": page.object_list,
        "currency": get_currency_symbol(),
        "page": page,
        "hx_url": reverse(
            "destinations:hotel_rooms_block",
            args=[hotel.id]
        ),
        "load_more_id": "hotel_rooms-load-more",
        "spinner_id": "hotel_rooms-spinner",
        "button_text": "Show more rooms"
    }

    return render(
        request=request,
        template_name="apps/destinations/includes/hotel_rooms_block.html",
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
