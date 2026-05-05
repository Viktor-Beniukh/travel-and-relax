from datetime import datetime

from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404
from django.urls import reverse

from apps.booking.models import Booking
from apps.booking.services.get_booked_ranges import get_booked_ranges
from apps.destinations.models import Room
from apps.main.services.htmx_utils import render_with_htmx
from apps.pricing.services.calculate_booking_price import calculate_booking_total_price
from apps.pricing.services.get_prices import format_price


def create_booking_view(request, room_id: int):
    room = get_object_or_404(Room, id=room_id)

    errors = {}
    form_data = request.POST if request.method == "POST" else {}

    non_field_errors = []
    field_errors = {}

    if request.method == "POST":

        form_data = request.POST

        try:
            guests_count = int(request.POST.get("guests_count", 1))
        except (TypeError, ValueError):
            guests_count = 1

        booking = Booking(
            room=room,
            check_in=request.POST.get("check_in"),
            check_out=request.POST.get("check_out"),
            guests_count=guests_count,
        )

        # authenticated user
        if request.user.is_authenticated:
            booking.user = request.user
            booking.email = request.user.email  # optional fallback
        else:
            booking.full_name = request.POST.get("full_name")
            booking.email = request.POST.get("email")
            booking.phone = request.POST.get("phone")

        try:
            booking.full_clean()
            booking.save()

            response = HttpResponse("")
            response["HX-Redirect"] = reverse(
                "booking:success",
                kwargs={"booking_id": booking.id}
            )
            return response

        except ValidationError as e:
            errors = e.message_dict if hasattr(e, "message_dict") else {"__all__": e.messages}

            non_field_errors = errors.get("__all__", [])
            field_errors = {k: v for k, v in errors.items() if k != "__all__"}

    booked_ranges = get_booked_ranges(room=room)

    context = {
        "room": room,
        "hotel": room.hotel,
        "errors": field_errors,
        "non_field_errors": non_field_errors,
        "form_data": form_data,
        "booked_ranges": booked_ranges,
    }

    return render(
        request=request,
        template_name="apps/booking/includes/booking_form.html",
        context=context
    )


def booking_success_view(request, booking_id: int):
    booking = get_object_or_404(
        Booking.objects.select_related("room", "room__hotel"),
        id=booking_id
    )

    context = {
        "title": "Travel & Relax - Booking Confirmed",
        "booking": booking,
        "page_name": "Booking Confirmed"
    }

    return render_with_htmx(
        request=request,
        template_name="apps/booking/booking_success.html",
        context=context
    )


def booking_price_preview(request, room_id):
    room = get_object_or_404(Room, id=room_id)

    check_in = request.GET.get("check_in")
    check_out = request.GET.get("check_out")

    if not check_in or not check_out:
        return HttpResponse("$0.00")

    check_in = datetime.strptime(check_in, "%Y-%m-%d").date()
    check_out = datetime.strptime(check_out, "%Y-%m-%d").date()

    result = calculate_booking_total_price(
        room=room, check_in=check_in, check_out=check_out
    )

    return HttpResponse(f"""
    <div>
      <div>Base: ${format_price(result.base)}</div>
      <div>Multiplier: x{format_price(result.multiplier)}</div>
      <div>Discount: -${format_price(result.discount)}</div>
      <hr>
      <strong>Total: ${format_price(result.total)}</strong>
    </div>
    """)
