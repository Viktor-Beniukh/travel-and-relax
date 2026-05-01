import json

from django.shortcuts import render

from apps.admin_crm.services.search_helper import get_search_query


def render_role_form_response(request, form, person):
    response = render(
        request=request,
        template_name="apps/admin_crm/partials/users/edit_role_form.html",
        context={"form": form, "person": person},
    )
    response["HX-Trigger"] = json.dumps({"openRoleModal": True})
    return response


def render_country_form_response(request, form, country):
    response = render(
        request=request,
        template_name="apps/admin_crm/partials/country/edit_country_form.html",
        context={
            "form": form,
            "country": country,
            "country_query": get_search_query(request=request)
        },
    )
    response["HX-Trigger"] = json.dumps({"openCountryModal": True})
    return response


def render_amenity_form_response(request, form, amenity):
    response = render(
        request=request,
        template_name="apps/admin_crm/partials/amenities/edit_amenity_form.html",
        context={
            "form": form,
            "amenity": amenity,
            "amenity_query": get_search_query(request=request)
        },
    )
    response["HX-Trigger"] = json.dumps({"openAmenityModal": True})
    return response


def render_destination_form_response(request, form, destination):
    response = render(
        request=request,
        template_name="apps/admin_crm/partials/destinations/edit_destination_form.html",
        context={"form": form, "destination": destination},
    )
    response["HX-Trigger"] = json.dumps({"openDestinationModal": True})
    return response


def render_hotel_form_response(request, form, hotel):
    response = render(
        request=request,
        template_name="apps/admin_crm/partials/hotels/hotel_edit_form.html",
        context={"hotel_form": form, "hotel": hotel},
    )

    return response


def render_room_form_response(request, form, room):
    response = render(
        request=request,
        template_name="apps/admin_crm/partials/rooms/room_edit_form.html",
        context={"room_form": form, "room": room},
    )

    return response


def render_room_notes_form_response(request, form, room):
    response = render(
        request=request,
        template_name="apps/admin_crm/partials/rooms/room_note_edit_form.html",
        context={"form": form, "room": room},
    )
    response["HX-Trigger"] = json.dumps({"openRoomNoteModal": True})
    return response


def render_discount_form_response(request, form, discount):
    response = render(
        request=request,
        template_name="apps/admin_crm/partials/pricing/discounts/edit_discount_form.html",
        context={"form": form, "discount": discount},
    )
    response["HX-Trigger"] = json.dumps({"openDiscountModal": True})
    return response


def render_seasonal_prices_form_response(request, form, seasonal):
    response = render(
        request=request,
        template_name="apps/admin_crm/partials/pricing/seasonal/edit_seasonal_form.html",
        context={"form": form, "seasonal": seasonal},
    )
    response["HX-Trigger"] = json.dumps({"openSeasonalModal": True})
    return response


def render_booking_notes_form_response(request, form, booking):
    response = render(
        request=request,
        template_name="apps/admin_crm/partials/bookings/booking_note_edit_form.html",
        context={"form": form, "booking": booking},
    )
    response["HX-Trigger"] = json.dumps({"openBookingNoteModal": True})
    return response
