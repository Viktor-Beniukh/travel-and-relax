import json
import os
import logging

from decimal import Decimal, InvalidOperation

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import render, get_object_or_404
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.admin_crm.decorators import admin_required
from apps.admin_crm.forms import (
    UserEditRole,
    CountryForm,
    AmenityForm,
    DestinationForm,
    DestinationEditForm,
    HotelCreateForm,
    HotelEditForm,
    HotelImageForm,
    RoomCreateForm,
    RoomEditForm,
    RoomImageForm,
    RoomNotesForm,
    RoomDiscountCreateForm,
    RoomDiscountEditForm,
    SeasonalPriceCreateForm,
    SeasonalPriceEditForm,
    BookingNotesForm
)
from apps.admin_crm.services.amenities_context import get_amenities_context
from apps.admin_crm.services.bookings_helper import get_bookings_context
from apps.admin_crm.services.comments_helper import get_comments_context
from apps.admin_crm.services.destinations_helper import (
    get_destinations_page,
    get_cached_destination
)
from apps.admin_crm.services.discount_helper import (
    get_discounts_context,
    get_discount_with_related
)
from apps.admin_crm.services.hotel_reviews_helper import (
    get_hotel_reviews,
    get_hotel_reviews_context
)
from apps.admin_crm.services.hotels_helper import (
    get_hotels_context,
    get_hotel_with_related
)
from apps.admin_crm.services.htmx_crm_utils import render_crm_with_htmx
from apps.admin_crm.services.payments_helper import get_payments_context
from apps.admin_crm.services.posts_helper import get_posts_context
from apps.admin_crm.services.refunds_helper import get_refunds_context
from apps.admin_crm.services.render_form_helper import (
    render_role_form_response,
    render_country_form_response,
    render_amenity_form_response,
    render_destination_form_response,
    render_hotel_form_response,
    render_room_form_response,
    render_room_notes_form_response,
    render_discount_form_response,
    render_seasonal_prices_form_response,
    render_booking_notes_form_response
)
from apps.admin_crm.services.reviews_context import get_reviews_context
from apps.admin_crm.services.rooms_helper import (
    get_rooms_context,
    get_room_with_related
)
from apps.admin_crm.services.search_helper import get_search_query
from apps.admin_crm.services.seasonal_price_helper import (
    get_seasonal_prices_context,
    get_seasonal_prices_with_related
)
from apps.admin_crm.services.subscribers_context import get_subscribers_context
from apps.blog.models import Post, Comment
from apps.booking.models import Booking
from apps.booking.services.booking_service import BookingService
from apps.destinations.models import (
    Country,
    Amenity,
    Destination,
    Hotel,
    HotelImage,
    Room,
    RoomImage
)
from apps.main.models import Review
from apps.pricing.models import RoomDiscount, SeasonalPrice
from apps.pricing.services.get_prices import get_currency_symbol
from apps.reviews.models import HotelReview

logger = logging.getLogger(__name__)

User = get_user_model()


@admin_required
def admin_dashboard_view(request):
    context = {
        "title": "Travel & Relax - Admin Dashboard"
    }

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/dashboard.html",
        context=context
    )


@admin_required
def all_users_view(request):
    persons = User.objects.select_related("profile").order_by("id")
    page_number = request.GET.get("page", 1)

    paginator = Paginator(persons, 10)
    page_obj = paginator.get_page(page_number)

    context = {
        "title": "Travel & Relax - All Users",
        "page_obj": page_obj,
        "persons": page_obj.object_list,
        "start_index": page_obj.start_index(),
    }

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/all_users.html",
        context=context
    )


@admin_required
def edit_user_role_view(request, person_id):
    person = get_object_or_404(User, id=person_id)

    if request.method == "POST":
        form = UserEditRole(request.POST, instance=person)
        if form.is_valid():
            form.save()

            response = render(
                request=request,
                template_name="apps/admin_crm/partials/users/person_role_td.html",
                context={"person": person},
            )

            response["HX-Trigger"] = json.dumps({
                "roleUpdated": {
                    "person_id": person.id,
                    "text": person.role or ""
                }
            })

            return response

        return render_role_form_response(
            request=request, form=form, person=person
        )

    form = UserEditRole(instance=person)

    return render_role_form_response(
        request=request, form=form, person=person
    )


@admin_required
def all_subscribers_view(request):
    context = get_subscribers_context(request=request)
    context["title"] = "Travel & Relax - All Subscribers"

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/all_subscribers.html",
        context=context
    )


@admin_required
def all_subscribers_view_partial(request):
    context = get_subscribers_context(request=request)

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/includes/subscribers/subscriber_block.html",
        context=context
    )


@admin_required
def all_reviews_view(request):
    context = get_reviews_context(request=request)
    context["title"] = "Travel & Relax - All Reviews"

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/all_reviews.html",
        context=context
    )


@admin_required
def all_reviews_view_partial(request):
    context = get_reviews_context(request=request)

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/includes/reviews/review_block.html",
        context=context
    )


@admin_required
def mark_review_as_checked_view(request, review_id: int):
    """Marks review checking (checked/unchecked)"""
    review = get_object_or_404(Review, id=review_id)

    if not review.is_checked:
        review.is_checked = True
        review.save(update_fields=["is_checked"])

    html = render_to_string(
        request=request,
        template_name="apps/admin_crm/partials/reviews/review_cell.html",
        context={"review": review},
    )

    return HttpResponse(html)


@admin_required
def toggle_review_as_published_view(request, review_id: int):
    """Toggles review publishing (yes/no)"""
    review = get_object_or_404(Review, id=review_id)

    if review.is_checked:
        review.is_published = not review.is_published
        review.save(update_fields=["is_published"])

    html = render_to_string(
        request=request,
        template_name="apps/admin_crm/partials/reviews/review_published_cell.html",
        context={"review": review},
    )

    return HttpResponse(html)


@admin_required
def crm_dictionary_view(request):
    country_query = request.GET.get("country_search", "")
    amenity_query = request.GET.get("amenity_search", "")

    countries = Country.objects.all()
    amenities = Amenity.objects.all()

    if country_query:
        countries = countries.filter(
            Q(name__icontains=country_query) |
            Q(code__icontains=country_query)
        )

    if amenity_query:
        amenities = amenities.filter(
            Q(name__icontains=amenity_query) |
            Q(icon__icontains=amenity_query)
        )

    context = {
        "title": "Travel & Relax - Countries & Amenities",
        "country_form": CountryForm(),
        "amenity_form": AmenityForm(),
        "countries": countries,
        "amenities": amenities,
        "country_query": country_query,
        "amenity_query": amenity_query,
    }

    if request.htmx:
        if "country_search" in request.GET:
            return render(
                request=request,
                template_name="apps/admin_crm/partials/country/countries_table.html",
                context=context
            )

        if "amenity_search" in request.GET:
            return render(
                request=request,
                template_name="apps/admin_crm/partials/amenities/amenities_table.html",
                context=context
            )

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/crm_dictionary.html",
        context=context
    )


@admin_required
def country_create_view(request):
    form = CountryForm(request.POST)

    if form.is_valid():
        form.save()

        countries = Country.objects.all()
        return render(
            request=request,
            template_name="apps/admin_crm/partials/country/countries_table.html",
            context={"countries": countries},
        )

    return render(
        request=request,
        template_name="apps/admin_crm/partials/country/country_form.html",
        context={"country_form": form},
        status=400
    )


@admin_required
def country_edit_view(request, country_id: int):
    country = get_object_or_404(Country, pk=country_id)

    if request.method == "POST":
        form = CountryForm(request.POST, instance=country)
        if form.is_valid():
            form.save()

            response = render(
                request=request,
                template_name="apps/admin_crm/partials/country/country_row.html",
                context={
                    "country": country,
                    "country_query": get_search_query(request=request)
                },
            )

            response["HX-Trigger"] = json.dumps({
                "countryUpdated": {
                    "country_id": country.id,
                    "code": country.code
                }
            })

            return response

        return render_country_form_response(
            request=request, form=form, country=country
        )

    form = CountryForm(instance=country)
    return render_country_form_response(
        request=request, form=form, country=country
    )


@admin_required
@require_POST
def country_delete_view(request, country_id: int):
    if request.method == "POST":
        country = get_object_or_404(Country, pk=country_id)
        country.delete()
        return HttpResponse("")


@admin_required
def amenity_create_view(request):
    form = AmenityForm(request.POST)

    if form.is_valid():
        form.save()

        context = get_amenities_context(request=request)

        return render(
            request=request,
            template_name="apps/admin_crm/partials/amenities/amenities_table.html",
            context=context,
        )

    return render(
        request=request,
        template_name="apps/admin_crm/partials/amenities/amenity_form.html",
        context={"amenity_form": form},
        status=400
    )


@admin_required
def amenity_edit_view(request, amenity_id: int):
    amenity = get_object_or_404(Amenity, pk=amenity_id)

    if request.method == "POST":
        form = AmenityForm(request.POST, instance=amenity)
        if form.is_valid():
            form.save()

            response = render(
                request=request,
                template_name="apps/admin_crm/partials/amenities/amenity_row.html",
                context={
                    "amenity": amenity,
                    "amenity_query": get_search_query(request=request)
                },
            )

            response["HX-Trigger"] = json.dumps({
                "amenityUpdated": {
                    "amenity_id": amenity.id,
                    "icon": amenity.icon
                }
            })

            return response

        return render_amenity_form_response(
            request=request, form=form, amenity=amenity
        )

    form = AmenityForm(instance=amenity)
    return render_amenity_form_response(
        request=request, form=form, amenity=amenity
    )


@admin_required
@require_POST
def amenity_delete_view(request, amenity_id: int):
    if request.method == "POST":
        amenity = get_object_or_404(Amenity, pk=amenity_id)
        amenity.delete()
        return HttpResponse("")


@admin_required
def destination_list_create_view(request):
    context = get_destinations_page(request=request)

    context.update({
        "form": DestinationForm(),
        "title": "Travel & Relax - Destinations",
    })

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/all_destinations.html",
        context=context
    )


@admin_required
def destination_block_view(request):
    context = get_destinations_page(request=request)

    return render(
        request=request,
        template_name="apps/admin_crm/includes/destinations/destination_block.html",
        context=context,
    )


@admin_required
def destination_create_view(request):
    form = DestinationForm(request.POST or None, request.FILES or None)

    if form.is_valid():
        form.save()

        response = HttpResponse("")
        response["HX-Trigger"] = json.dumps({
            "destinationCreated": True
        })
        return response

    return render(
        request=request,
        template_name="apps/admin_crm/partials/destinations/destination_form.html",
        context={"form": form},
        status=400
    )


@admin_required
def destination_edit_view(request, destination_id: int):
    destination = get_object_or_404(Destination, pk=destination_id)

    if request.method == "POST":
        form = DestinationEditForm(request.POST, request.FILES, instance=destination)
        if form.is_valid():
            form.save()

            response = render(
                request=request,
                template_name="apps/admin_crm/partials/destinations/destination_row.html",
                context={"destination": destination},
            )

            response["HX-Trigger"] = json.dumps({
                "destinationUpdated": {
                    "destination_id": destination.id,
                }
            })

            return response

        return render_destination_form_response(
            request=request, form=form, destination=destination
        )

    form = DestinationEditForm(instance=destination)
    return render_destination_form_response(
        request=request, form=form, destination=destination
    )


@admin_required
@require_POST
def destination_delete_view(request, destination_id: int):
    if request.method == "POST":
        destination = get_object_or_404(Destination, pk=destination_id)

        if destination.image:
            if os.path.isfile(destination.image.path):
                os.remove(destination.image.path)

        destination.delete()

        context = get_destinations_page(request=request)

        return render(
            request=request,
            template_name="apps/admin_crm/includes/destinations/destination_block.html",
            context=context
        )


@admin_required
def toggle_destination_field_view(request, destination_id: int, field: str):
    allowed_fields = {
        "is_popular": "apps/admin_crm/partials/destinations/destination_popular_cell.html",
        "is_active": "apps/admin_crm/partials/destinations/destination_active_cell.html",
    }

    if field not in allowed_fields:
        return HttpResponse(status=400)

    destination = get_object_or_404(Destination, pk=destination_id)

    current_value = getattr(destination, field)
    setattr(destination, field, not current_value)
    destination.save(update_fields=[field])

    html = render_to_string(
        template_name=allowed_fields[field],
        context={"destination": destination},
        request=request,
    )

    return HttpResponse(html)


@admin_required
def destination_detail_view(request, destination_id: int):
    destination = get_cached_destination(
        destination_id=destination_id
    )

    return render(
        request=request,
        template_name="apps/admin_crm/partials/destinations/destination_detail_modal.html",
        context={"destination": destination},
    )


@admin_required
def hotel_list_view(request):
    context = get_hotels_context(request=request)

    context.update({
        "form": HotelCreateForm(),
        "title": "Travel & Relax - Hotels",
    })

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/all_hotels.html",
        context=context
    )


@admin_required
def hotel_block_view(request):
    context = get_hotels_context(request=request)

    return render(
        request=request,
        template_name="apps/admin_crm/includes/hotels/hotel_block.html",
        context=context,
    )


@admin_required
def hotel_detail_view(request, hotel_id: int):
    hotel = get_hotel_with_related(hotel_id=hotel_id)

    context = {
        "title": f"Travel & Relax - {hotel.name}",
        "hotel": hotel,
        "hotel_form": HotelEditForm(instance=hotel),
        "image_form": HotelImageForm(),
    }

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/hotel_detail.html",
        context=context
    )


@admin_required
def hotel_create_view(request):
    form = HotelCreateForm(request.POST or None)

    if form.is_valid():
        form.save()

        response = HttpResponse("")
        response["HX-Trigger"] = json.dumps({
            "hotelCreated": True
        })
        return response

    return render(
        request=request,
        template_name="apps/admin_crm/partials/hotels/hotel_create_form.html",
        context={"form": form},
        status=400
    )


@admin_required
def hotel_edit_view(request, hotel_id: int):
    hotel = get_hotel_with_related(hotel_id=hotel_id)

    if request.method == "POST":
        form = HotelEditForm(request.POST, instance=hotel)
        if form.is_valid():
            hotel = form.save()

            context = {
                "title": f"Travel & Relax - {hotel.name}",
                "hotel_form": form,
                "hotel": hotel
            }

            response = render(
                request=request,
                template_name="apps/admin_crm/partials/hotels/hotel_card_body.html",
                context=context,
            )
            response["HX-Trigger"] = json.dumps({
                "hotelSaved": True
            })
            return response

        return render_hotel_form_response(
            request=request, form=form, hotel=hotel
        )

    form = HotelEditForm(instance=hotel)

    return render_hotel_form_response(
        request=request, form=form, hotel=hotel
    )


@admin_required
@require_POST
def hotel_delete_view(request, hotel_id: int):
    if request.method == "POST":
        hotel = get_hotel_with_related(hotel_id=hotel_id)
        hotel.delete()

        context = get_hotels_context(request=request)

        return render(
            request=request,
            template_name="apps/admin_crm/includes/hotels/hotel_block.html",
            context=context
        )


@admin_required
def hotel_image_upload_view(request, hotel_id: int):
    hotel = get_object_or_404(Hotel, id=hotel_id)

    form = HotelImageForm(request.POST or None, request.FILES or None)

    if request.method == "POST" and form.is_valid():
        image = form.save(commit=False)
        image.hotel = hotel

        if image.is_main:
            HotelImage.objects.filter(
                hotel=hotel,
                is_main=True
            ).update(is_main=False)

        image.save()

        form = HotelImageForm()

    return render(
        request=request,
        template_name="apps/admin_crm/partials/hotels/hotel_images_wrapper.html",
        context={
            "hotel": hotel,
            "image_form": form,
        }
    )


@admin_required
def hotel_image_delete_view(request, image_id: int):
    image = get_object_or_404(HotelImage, id=image_id)
    hotel_id = image.hotel_id

    if image.image:
        if os.path.isfile(image.image.path):
            os.remove(image.image.path)

    image.delete()

    hotel = get_hotel_with_related(hotel_id=hotel_id)

    return render(
        request=request,
        template_name="apps/admin_crm/partials/hotels/hotel_images_block.html",
        context={"hotel": hotel}
    )


@admin_required
def toggle_hotel_field_view(request, hotel_id: int, field: str):
    allowed_fields = {
        "is_active": "apps/admin_crm/partials/hotels/hotel_active_cell.html",
    }

    if field not in allowed_fields:
        return HttpResponse(status=400)

    hotel = get_object_or_404(Hotel, pk=hotel_id)

    current_value = getattr(hotel, field)
    setattr(hotel, field, not current_value)
    hotel.save(update_fields=[field])

    html = render_to_string(
        template_name=allowed_fields[field],
        context={"hotel": hotel},
        request=request,
    )

    return HttpResponse(html)


@admin_required
def room_list_view(request):
    context = get_rooms_context(request=request)

    context.update({
        "form": RoomCreateForm(),
        "currency": get_currency_symbol(),
        "title": "Travel & Relax - Rooms",
    })

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/all_rooms.html",
        context=context
    )


@admin_required
def room_block_view(request):
    context = get_rooms_context(request=request)

    context.update({
        "currency": get_currency_symbol()
    })

    return render(
        request=request,
        template_name="apps/admin_crm/includes/rooms/room_block.html",
        context=context,
    )


@admin_required
def room_detail_view(request, room_id: int):
    room = get_room_with_related(room_id=room_id)

    if room.notes:
        room.last_note_read = timezone.now()
        room.save(update_fields=["last_note_read"])

    context = {
        "title": f"Travel & Relax - {room.name}",
        "room": room,
        "room_form": RoomEditForm(instance=room),
        "room_image_form": RoomImageForm(),
        "currency": get_currency_symbol()
    }

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/room_detail.html",
        context=context
    )


@admin_required
def room_create_view(request):
    form = RoomCreateForm(request.POST or None)

    if form.is_valid():
        form.save()

        response = HttpResponse("")
        response["HX-Trigger"] = json.dumps({
            "roomCreated": True
        })
        return response

    return render(
        request=request,
        template_name="apps/admin_crm/partials/rooms/room_create_form.html",
        context={"form": form},
        status=400
    )


@admin_required
def room_edit_view(request, room_id: int):
    room = get_room_with_related(room_id=room_id)

    if request.method == "POST":
        form = RoomEditForm(request.POST, instance=room)
        if form.is_valid():
            room = form.save()

            context = {
                "title": f"Travel & Relax - {room.name}",
                "room_form": form,
                "room": room,
                "currency": get_currency_symbol()
            }

            response = render(
                request=request,
                template_name="apps/admin_crm/partials/rooms/room_card_body.html",
                context=context,
            )
            response["HX-Trigger"] = json.dumps({
                "roomSaved": True
            })
            return response

        return render_room_form_response(
            request=request, form=form, room=room
        )

    form = RoomEditForm(instance=room)

    return render_room_form_response(
        request=request, form=form, room=room
    )


@admin_required
@require_POST
def room_delete_view(request, room_id: int):
    if request.method == "POST":
        room = get_room_with_related(room_id=room_id)
        room.delete()

        context = get_rooms_context(request=request)

        return render(
            request=request,
            template_name="apps/admin_crm/includes/rooms/room_block.html",
            context=context
        )


@admin_required
def room_image_upload_view(request, room_id: int):
    room = get_object_or_404(Room, id=room_id)

    form = RoomImageForm(request.POST or None, request.FILES or None)

    if request.method == "POST" and form.is_valid():
        image = form.save(commit=False)
        image.room = room

        if image.is_main:
            RoomImage.objects.filter(
                room=room,
                is_main=True
            ).update(is_main=False)

        image.save()

        form = RoomImageForm()

    return render(
        request=request,
        template_name="apps/admin_crm/partials/rooms/room_images_wrapper.html",
        context={
            "room": room,
            "room_image_form": form,
        }
    )


@admin_required
def room_image_delete_view(request, image_id: int):
    image = get_object_or_404(RoomImage, id=image_id)
    room_id = image.room_id

    if image.image:
        if os.path.isfile(image.image.path):
            os.remove(image.image.path)

    image.delete()

    room = get_room_with_related(room_id=room_id)

    return render(
        request=request,
        template_name="apps/admin_crm/partials/rooms/room_images_block.html",
        context={"room": room}
    )


@admin_required
def toggle_room_field_view(request, room_id: int, field: str):
    allowed_fields = {
        "is_available": "apps/admin_crm/partials/rooms/room_available_cell.html",
    }

    if field not in allowed_fields:
        return HttpResponse(status=400)

    room = get_object_or_404(Room, pk=room_id)

    current_value = getattr(room, field)
    setattr(room, field, not current_value)
    room.save(update_fields=[field])

    html = render_to_string(
        template_name=allowed_fields[field],
        context={"room": room},
        request=request,
    )

    return HttpResponse(html)


@admin_required
def room_notes_edit_view(request, room_id):
    room = get_object_or_404(Room, pk=room_id)

    if request.method == "POST":
        form = RoomNotesForm(request.POST, instance=room)
        if form.is_valid():

            old_notes = Room.objects.get(pk=room.id).notes
            room = form.save(commit=False)

            if room.notes != old_notes:
                room.last_note_update = timezone.now()

            room.save()

            response = render(
                request=request,
                template_name="apps/admin_crm/partials/rooms/room_notes_cell.html",
                context={"room": room},
            )

            response["HX-Trigger"] = json.dumps({
                "roomNotesUpdated": {
                    "room_id": room.id,
                }
            })

            return response

        return render_room_notes_form_response(
            request=request, form=form, room=room
        )

    form = RoomNotesForm(instance=room)

    return render_room_notes_form_response(
        request=request, form=form, room=room
    )


@admin_required
@require_POST
def room_notes_delete_view(request, room_id):
    room = get_object_or_404(Room, pk=room_id)

    if request.method == "POST":

        if room.notes:
            room.notes = ""
            room.last_note_update = timezone.now()
            room.last_note_read = timezone.now()  # so that it does not glow like unread
            room.save(update_fields=["notes", "last_note_update", "last_note_read"])

        return render(
            request=request,
            template_name="apps/admin_crm/partials/rooms/room_notes.html",
            context={"room": room}
        )


@admin_required
def room_price_update_view(request, room_id):
    room = get_object_or_404(Room, pk=room_id)

    error = None
    raw_price = None

    if request.method == "POST":
        raw_price = request.POST.get("price_per_night")

        try:
            if raw_price is None or raw_price == "":
                error = "Price is required"
                raise InvalidOperation("Price is required")

            price = Decimal(raw_price)
            if price < 0:
                error = "Price must be positive"
                raise InvalidOperation("Price must be positive")

            if price != room.price_per_night:
                room.price_per_night = price
                room.save(update_fields=["price_per_night"])

            # ✅ SUCCESS → display
            return render(
                request=request,
                template_name="apps/admin_crm/partials/rooms/room_price_cell.html",
                context={"room": room, "currency": get_currency_symbol()}
            )
        except (InvalidOperation, TypeError):
            if not error:
                error = "Invalid price. Please enter a valid positive number."
            logger.warning("Invalid price input.")

    # ❌ ERROR → return form back
    return render(
        request=request,
        template_name="apps/admin_crm/partials/rooms/room_price_edit_form.html",
        context={
            "room": room,
            "error": error,
            "submitted_value": raw_price
        }
    )


@admin_required
def room_price_display_edit_form_view(request, room_id):
    room = get_object_or_404(Room, pk=room_id)

    return render(
        request=request,
        template_name="apps/admin_crm/partials/rooms/room_price_edit_form.html",
        context={"room": room}
    )


@admin_required
def discount_list_view(request):
    context = get_discounts_context(request=request)

    context.update({
        "form": RoomDiscountCreateForm(),
        "currency": get_currency_symbol(),
        "title": "Travel & Relax - Discounts",
    })

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/discount_list.html",
        context=context
    )


@admin_required
def discount_block_view(request):
    context = get_discounts_context(request=request)

    context.update({
        "currency": get_currency_symbol(),
    })

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/includes/pricing/discounts/discount_block.html",
        context=context
    )


@admin_required
def discount_create_view(request):
    form = RoomDiscountCreateForm(request.POST or None)

    if form.is_valid():
        form.save()

        form = RoomDiscountCreateForm()

        response = render(
            request=request,
            template_name=(
                "apps/admin_crm/partials/pricing/discounts/discount_create_form.html"
            ),
            context={"form": form},
        )

        response["HX-Trigger"] = json.dumps({
            "discountCreated": True
        })
        return response

    return render(
        request=request,
        template_name=(
            "apps/admin_crm/partials/pricing/discounts/discount_create_form.html"
        ),
        context={"form": form},
    )


@admin_required
def toggle_discount_field_view(request, discount_id: int, field: str):
    allowed_fields = {
        "is_active": "apps/admin_crm/partials/pricing/discounts/discount_active_cell.html",
    }

    if field not in allowed_fields:
        return HttpResponse(status=400)

    discount = get_object_or_404(RoomDiscount, pk=discount_id)

    current_value = getattr(discount, field)
    setattr(discount, field, not current_value)
    discount.save(update_fields=[field])

    html = render_to_string(
        template_name=allowed_fields[field],
        context={"discount": discount},
        request=request,
    )

    return HttpResponse(html)


@admin_required
def discount_edit_view(request, discount_id: int):
    discount = get_discount_with_related(discount_id=discount_id)

    if request.method == "POST":
        form = RoomDiscountEditForm(request.POST, instance=discount)
        if form.is_valid():
            form.save()

            response = render(
                request=request,
                template_name="apps/admin_crm/partials/pricing/discounts/discount_row.html",
                context={"discount": discount, "currency": get_currency_symbol()},
            )

            response["HX-Trigger"] = json.dumps({
                "discountUpdated": {
                    "discount_id": discount.id,
                }
            })

            return response

        return render_discount_form_response(
            request=request, form=form, discount=discount
        )

    form = RoomDiscountEditForm(instance=discount)
    return render_discount_form_response(
        request=request, form=form, discount=discount
    )


@admin_required
@require_POST
def discount_delete_view(request, discount_id: int):
    if request.method == "POST":
        discount = get_discount_with_related(discount_id=discount_id)
        discount.delete()

        context = get_discounts_context(request=request)

        context.update({
            "currency": get_currency_symbol(),
        })

        return render(
            request=request,
            template_name="apps/admin_crm/includes/pricing/discounts/discount_block.html",
            context=context
        )


@admin_required
def discount_value_update_view(request, discount_id):
    discount = get_object_or_404(RoomDiscount, pk=discount_id)

    error = None
    raw_value = None

    if request.method == "POST":
        raw_value = request.POST.get("value")

        try:
            if raw_value is None or raw_value == "":
                error = "Value is required"
                raise InvalidOperation("Value is required")

            value = Decimal(raw_value)
            if value < 0:
                error = "Value must be positive"
                raise InvalidOperation("Value must be positive")

            if value != discount.value:
                discount.value = value
                discount.save(update_fields=["value"])

            # ✅ SUCCESS → display
            return render(
                request=request,
                template_name=(
                    "apps/admin_crm/partials/pricing/discounts/discount_value_cell.html"
                ),
                context={"discount": discount, "currency": get_currency_symbol()}
            )
        except (InvalidOperation, TypeError):
            if not error:
                error = "Invalid value. Please enter a valid positive number."
            logger.warning("Invalid value input.")

    # ❌ ERROR → return form back
    return render(
        request=request,
        template_name=(
            "apps/admin_crm/partials/pricing/discounts/discount_value_edit_form.html"
        ),
        context={
            "discount": discount,
            "error": error,
            "submitted_value": raw_value
        }
    )


@admin_required
def discount_value_display_edit_form_view(request, discount_id):
    discount = get_object_or_404(RoomDiscount, pk=discount_id)

    return render(
        request=request,
        template_name=(
            "apps/admin_crm/partials/pricing/discounts/discount_value_edit_form.html"
        ),
        context={"discount": discount}
    )


@admin_required
def discount_priority_update_view(request, discount_id):
    discount = get_object_or_404(RoomDiscount, pk=discount_id)

    error = None
    raw_priority = None

    if request.method == "POST":
        raw_priority = request.POST.get("priority")

        try:
            if raw_priority is None or raw_priority.strip() == "":
                raise ValueError("Value is required")

            priority = int(raw_priority)
            if priority < 0:
                error = "Priority must be zero or greater"
                raise ValueError()

            if priority != discount.priority:
                discount.priority = priority
                discount.save(update_fields=["priority"])

            # ✅ SUCCESS → display
            return render(
                request=request,
                template_name=(
                    "apps/admin_crm/partials/pricing/discounts/discount_priority_cell.html"
                ),
                context={"discount": discount}
            )
        except (ValueError, TypeError):
            if not error:
                error = "Invalid priority. Please enter a valid number."

            logger.warning("Invalid priority input")

    # ❌ ERROR → return form back
    return render(
        request=request,
        template_name=(
            "apps/admin_crm/partials/pricing/discounts/discount_priority_edit_form.html"
        ),
        context={
            "discount": discount,
            "error": error,
            "submitted_value": raw_priority
        }
    )


@admin_required
def discount_priority_display_edit_form_view(request, discount_id):
    discount = get_object_or_404(RoomDiscount, pk=discount_id)

    return render(
        request=request,
        template_name=(
            "apps/admin_crm/partials/pricing/discounts/discount_priority_edit_form.html"
        ),
        context={"discount": discount}
    )


@admin_required
def seasonal_price_list_view(request):
    context = get_seasonal_prices_context(request=request)

    context.update({
        "form": SeasonalPriceCreateForm(),
        "title": "Travel & Relax - Seasonal Prices",
    })

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/seasonal_price_list.html",
        context=context
    )


@admin_required
def seasonal_price_block_view(request):
    context = get_seasonal_prices_context(request=request)

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/includes/pricing/seasonal/seasonal_block.html",
        context=context
    )


@admin_required
def seasonal_price_create_view(request):
    form = SeasonalPriceCreateForm(request.POST or None)

    if form.is_valid():
        form.save()

        form = SeasonalPriceCreateForm()

        response = render(
            request=request,
            template_name=(
                "apps/admin_crm/partials/pricing/seasonal/seasonal_create_form.html"
            ),
            context={"form": form},
        )

        response["HX-Trigger"] = json.dumps({
            "seasonalCreated": True
        })
        return response

    return render(
        request=request,
        template_name=(
            "apps/admin_crm/partials/pricing/seasonal/seasonal_create_form.html"
        ),
        context={"form": form},
    )


@admin_required
def seasonal_price_edit_view(request, seasonal_id: int):
    seasonal = get_seasonal_prices_with_related(seasonal_id=seasonal_id)

    if request.method == "POST":
        form = SeasonalPriceEditForm(request.POST, instance=seasonal)
        if form.is_valid():
            form.save()

            response = render(
                request=request,
                template_name="apps/admin_crm/partials/pricing/seasonal/seasonal_row.html",
                context={"seasonal": seasonal},
            )

            response["HX-Trigger"] = json.dumps({
                "seasonalUpdated": {
                    "seasonal_id": seasonal.id,
                }
            })

            return response

        return render_seasonal_prices_form_response(
            request=request, form=form, seasonal=seasonal
        )

    form = SeasonalPriceEditForm(instance=seasonal)
    return render_seasonal_prices_form_response(
        request=request, form=form, seasonal=seasonal
    )


@admin_required
@require_POST
def seasonal_price_delete_view(request, seasonal_id: int):
    if request.method == "POST":
        seasonal = get_seasonal_prices_with_related(seasonal_id=seasonal_id)
        seasonal.delete()

        context = get_seasonal_prices_context(request=request)

        return render(
            request=request,
            template_name="apps/admin_crm/includes/pricing/seasonal/seasonal_block.html",
            context=context
        )


@admin_required
def seasonal_price_multiplier_update_view(request, seasonal_id):
    seasonal = get_object_or_404(SeasonalPrice, pk=seasonal_id)

    error = None
    raw_multiplier = None

    if request.method == "POST":
        raw_multiplier = request.POST.get("price_multiplier")

        try:
            if raw_multiplier is None or raw_multiplier == "":
                error = "Price multiplier is required"
                raise InvalidOperation("Price multiplier is required")

            price_multiplier = Decimal(raw_multiplier)

            if price_multiplier != seasonal.price_multiplier:
                seasonal.price_multiplier = price_multiplier
                seasonal.full_clean(exclude=["name", "room", "date_from", "date_to"])
                seasonal.save(update_fields=["price_multiplier"])

            # ✅ SUCCESS → display
            return render(
                request=request,
                template_name=(
                    "apps/admin_crm/partials/pricing/seasonal/seasonal_price_multiplier_cell.html"
                ),
                context={"seasonal": seasonal}
            )
        except (InvalidOperation, TypeError):
            if not error:
                error = "Invalid price multiplier. Please enter a valid number."
            logger.warning("Invalid price multiplier input.")

        except ValidationError as e:
            # 🔥 catch MinValue / MaxValue
            error = list(e.messages)[0]

    # ❌ ERROR → return form back
    return render(
        request=request,
        template_name=(
            "apps/admin_crm/partials/pricing/seasonal/seasonal_price_multiplier_edit_form.html"
        ),
        context={
            "seasonal": seasonal,
            "error": error,
            "submitted_value": raw_multiplier
        }
    )


@admin_required
def seasonal_price_multiplier_display_edit_form_view(request, seasonal_id):
    seasonal = get_object_or_404(SeasonalPrice, pk=seasonal_id)

    return render(
        request=request,
        template_name=(
            "apps/admin_crm/partials/pricing/seasonal/seasonal_price_multiplier_edit_form.html"
        ),
        context={"seasonal": seasonal}
    )


@admin_required
def booking_list_view(request):
    context = get_bookings_context(request=request)

    context.update({
        "title": "Travel & Relax - All Bookings",
        "currency": get_currency_symbol()
    })

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/all_bookings.html",
        context=context
    )


@admin_required
def booking_block_view(request):
    context = get_bookings_context(request=request)

    context.update({
        "currency": get_currency_symbol()
    })

    return render(
        request=request,
        template_name="apps/admin_crm/includes/bookings/booking_block.html",
        context=context
    )


@admin_required
def booking_notes_edit_view(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id)

    if request.method == "POST":
        form = BookingNotesForm(request.POST, instance=booking)
        if form.is_valid():

            old_notes = Booking.objects.get(pk=booking.id).notes
            booking = form.save(commit=False)

            if booking.notes != old_notes:
                booking.last_note_update = timezone.now()

            booking.save()

            response = render(
                request=request,
                template_name="apps/admin_crm/partials/bookings/booking_notes_cell.html",
                context={"booking": booking},
            )

            response["HX-Trigger"] = json.dumps({
                "bookingNotesUpdated": {
                    "booking_id": booking.id,
                }
            })

            return response

        return render_booking_notes_form_response(
            request=request, form=form, booking=booking
        )

    form = BookingNotesForm(instance=booking)

    return render_booking_notes_form_response(
        request=request, form=form, booking=booking
    )


@admin_required
def booking_detail_view(request, booking_id: int):
    booking = get_object_or_404(Booking, pk=booking_id)

    booking.refresh_from_db()

    if booking.notes:
        booking.last_note_read = timezone.now()
        booking.save(update_fields=["last_note_read"])

    response = render(
        request=request,
        template_name="apps/admin_crm/partials/bookings/booking_notes_detail.html",
        context={"booking": booking},
    )

    response["HX-Trigger"] = json.dumps({
        "bookingNotesRead": {
            "booking_id": booking.id,
        }
    })

    return response


@admin_required
@require_POST
def booking_notes_delete_view(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id)

    if request.method == "POST":

        if booking.notes:
            booking.notes = ""
            booking.last_note_update = timezone.now()
            booking.last_note_read = timezone.now()  # so that it does not glow like unread
            booking.save(update_fields=["notes", "last_note_update", "last_note_read"])

        response = render(
            request=request,
            template_name="apps/admin_crm/partials/bookings/booking_notes_detail.html",
            context={"booking": booking}
        )

        response["HX-Trigger"] = json.dumps({
            "bookingNotesDeleted": {
                "booking_id": booking.id,
            }
        })

        return response


@admin_required
def booking_notes_cell_view(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id)

    return render(
        request=request,
        template_name="apps/admin_crm/partials/bookings/booking_notes_cell.html",
        context={"booking": booking},
    )


@admin_required
@require_POST
def booking_confirm_view(request, booking_id):

    booking = get_object_or_404(Booking, pk=booking_id)

    if booking.status != Booking.Status.PENDING:
        return HttpResponseBadRequest("Cannot confirm this booking")

    BookingService.change_status(
        booking=booking,
        new_status=Booking.Status.CONFIRMED,
        by_system=True,
        changed_by=request.user
    )

    context = {
        "booking": booking,
    }

    return render(
        request=request,
        template_name="apps/admin_crm/partials/bookings/booking_row.html",
        context=context
    )


@admin_required
@require_POST
def booking_cancel_view(request, booking_id):

    booking = get_object_or_404(Booking, pk=booking_id)

    try:
        BookingService.change_status(
            booking=booking,
            new_status=Booking.Status.CANCELLED,
            by_system=True,
            changed_by=request.user
        )
    except ValueError:
        return HttpResponseBadRequest("Invalid status transition")

    context = {
        "booking": booking,
    }

    return render(
        request=request,
        template_name="apps/admin_crm/partials/bookings/booking_row.html",
        context=context
    )


@admin_required
def get_all_hotel_reviews(request):
    context = get_hotel_reviews_context(request=request)
    context.update({
        "title": "Travel & Relax - Hotel Reviews",
    })

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/hotel_review_list.html",
        context=context
    )


@admin_required
def get_all_hotel_reviews_block(request):
    context = get_hotel_reviews_context(request=request)

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/includes/hotel_reviews/hotel_review_block.html",
        context=context
    )


@admin_required
def get_all_hotel_reviews_table_body(request):
    reviews = get_hotel_reviews()

    return render(
        request=request,
        template_name="apps/admin_crm/includes/hotel_reviews/hotel_reviews_table_body.html",
        context={"reviews": reviews}
    )


@admin_required
def hotel_review_detail_view(request, review_id):

    review = get_object_or_404(
        HotelReview.objects.select_related(
            "user",
            "user__profile",
            "hotel",
            "booking",
        ).prefetch_related(
            "hotelreview_set"
        ),
        pk=review_id
    )

    context = {
        "review": review
    }

    return render(
        request=request,
        template_name="apps/admin_crm/partials/hotel_reviews/hotel_review_detail.html",
        context=context
    )


@admin_required
def toggle_hotel_reviews_field_view(request, review_id: int, field: str):
    allowed_fields = {
        "is_published": "apps/admin_crm/partials/hotel_reviews/hotel_reviews_published_cell.html",
    }

    if field not in allowed_fields:
        return HttpResponse(status=400)

    review = get_object_or_404(HotelReview, pk=review_id)

    current_value = getattr(review, field)
    setattr(review, field, not current_value)
    review.save(update_fields=[field])

    html = render_to_string(
        template_name=allowed_fields[field],
        context={"review": review},
        request=request,
    )

    return HttpResponse(html)


@admin_required
@require_POST
def create_review_reply_view(request, review_id):

    review = get_object_or_404(
        HotelReview,
        pk=review_id,
        parent__isnull=True
    )

    if review.user_id == request.user.id:
        return render(
            request=request,
            template_name="apps/admin_crm/partials/hotel_reviews/reply_error.html",
            context={"error": "Cannot reply to your own review"}
        )

    comment = request.POST.get("comment", "").strip()

    if not comment:
        return render(
            request=request,
            template_name="apps/admin_crm/partials/hotel_reviews/reply_error.html",
            context={"error": "Comment is required"}
        )

    HotelReview.objects.create(
        user=request.user,
        hotel=review.hotel,
        parent=review,
        comment=comment,
        is_published=True,
    )

    review.refresh_from_db()

    return render(
        request=request,
        template_name="apps/admin_crm/partials/hotel_reviews/reply_success.html",
        context={"review": review}
    )


@admin_required
@require_POST
def hotel_review_delete_view(request, review_id: int):

    review = get_object_or_404(
        HotelReview,
        pk=review_id,
        parent__isnull=False
    )
    review.delete()

    reviews = get_hotel_reviews()

    context = {
        "reviews": reviews
    }

    return render(
        request=request,
        template_name="apps/admin_crm/includes/hotel_reviews/hotel_review_block.html",
        context=context
    )


@admin_required
def post_list_view(request):
    context = {
        "title": "Travel & Relax - Posts",
    }

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/all_posts.html",
        context=context
    )


@admin_required
def post_block_view(request):
    context = get_posts_context(request=request)

    return render(
        request=request,
        template_name="apps/admin_crm/includes/blog/post_block.html",
        context=context,
    )


@admin_required
def post_detail_view(request, post_id: int):
    post = get_object_or_404(Post, pk=post_id)

    return render(
        request=request,
        template_name="apps/admin_crm/partials/blog/post_detail_modal.html",
        context={"post": post},
    )


@admin_required
def toggle_post_field_view(request, post_id: int, field: str):
    allowed_fields = {
        "is_published": "apps/admin_crm/partials/blog/post_published_cell.html",
    }

    if field not in allowed_fields:
        return HttpResponse(status=400)

    post = get_object_or_404(Post, pk=post_id)

    current_value = getattr(post, field)
    setattr(post, field, not current_value)
    post.save(update_fields=[field])

    html = render_to_string(
        template_name=allowed_fields[field],
        context={"post": post},
        request=request,
    )

    return HttpResponse(html)


@admin_required
def comment_list_view(request):
    context = {
        "title": "Travel & Relax - Comments",
    }

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/all_comments.html",
        context=context
    )


@admin_required
def comment_block_view(request):
    context = get_comments_context(request=request)

    return render(
        request=request,
        template_name="apps/admin_crm/includes/blog/comment_block.html",
        context=context,
    )


@admin_required
def comment_detail_view(request, comment_id: int):
    comment = get_object_or_404(Comment, pk=comment_id)

    return render(
        request=request,
        template_name="apps/admin_crm/partials/blog/comment_detail_modal.html",
        context={"comment": comment},
    )


@admin_required
def toggle_comment_field_view(request, comment_id: int, field: str):
    allowed_fields = {
        "is_approved": "apps/admin_crm/partials/blog/comment_approved_cell.html",
    }

    if field not in allowed_fields:
        return HttpResponse(status=400)

    comment = get_object_or_404(Comment, pk=comment_id)

    current_value = getattr(comment, field)
    setattr(comment, field, not current_value)
    comment.save(update_fields=[field])

    html = render_to_string(
        template_name=allowed_fields[field],
        context={"comment": comment},
        request=request,
    )

    return HttpResponse(html)


@admin_required
def payment_list_view(request):
    context = get_payments_context(request=request)

    context.update({
        "title": "Travel & Relax - Payments",
        "currency": get_currency_symbol()
    })

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/all_payments.html",
        context=context
    )


@admin_required
def payment_block_view(request):
    context = get_payments_context(request=request)

    context.update({
        "currency": get_currency_symbol()
    })

    return render(
        request=request,
        template_name="apps/admin_crm/includes/payments/payment_block.html",
        context=context,
    )


@admin_required
def refund_list_view(request):
    context = get_refunds_context(request=request)

    context.update({
        "title": "Travel & Relax - Refunds",
        "currency": get_currency_symbol()
    })

    return render_crm_with_htmx(
        request=request,
        template_name="apps/admin_crm/pages/all_refunds.html",
        context=context
    )


@admin_required
def refund_block_view(request):
    context = get_refunds_context(request=request)

    context.update({
        "currency": get_currency_symbol()
    })

    return render(
        request=request,
        template_name="apps/admin_crm/includes/payments/refund_block.html",
        context=context,
    )
