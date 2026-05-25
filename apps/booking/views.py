from datetime import date

from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import render, get_object_or_404
from django.urls import reverse

from apps.booking.models import Booking
from apps.booking.services.booking_service import BookingService
from apps.booking.services.constants import CALENDAR_DAYS
from apps.booking.services.get_booked_ranges import get_booked_ranges
from apps.booking.services.get_parse_date import safe_parse_date
from apps.booking.services.price_calendar import get_price_calendar
from apps.destinations.models import Room
from apps.main.services.htmx_utils import render_with_htmx
from apps.pricing.services.calculate_booking_price import calculate_booking_total_price
from apps.pricing.services.get_prices import format_price, display_price, get_currency_symbol
from apps.notifications.tasks.email_tasks import send_booking_created_email_task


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
            check_in_raw = request.POST.get("check_in")
            check_out_raw = request.POST.get("check_out")
        except (TypeError, ValueError):
            guests_count = 1
            check_in_raw = None
            check_out_raw = None

        booking = Booking(
            room=room,
            check_in=safe_parse_date(check_in_raw),
            check_out=safe_parse_date(check_out_raw),
            guests_count=guests_count,
            price_per_night_snapshot=room.price_per_night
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
            # booking.full_clean()
            booking.save()

            transaction.on_commit(
                lambda: send_booking_created_email_task.delay(booking_id=booking.id)
            )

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

    booked_ranges = get_booked_ranges(room=room, as_json=True)

    context = {
        "room": room,
        "hotel": room.hotel,
        "errors": field_errors,
        "non_field_errors": non_field_errors,
        "form_data": form_data,
        "booked_ranges": booked_ranges,
        "currency": get_currency_symbol(),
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
        "currency": get_currency_symbol(),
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
        return HttpResponse("")

    check_in = safe_parse_date(value=check_in)
    check_out = safe_parse_date(value=check_out)

    if not check_in or not check_out:
        return HttpResponse("")

    result = calculate_booking_total_price(
        room=room, check_in=check_in, check_out=check_out
    )

    duration = (check_out - check_in).days

    return HttpResponse(f"""
    <div>
      <div>Stay: {duration} night(s)</div>
      <div>Base: {display_price(result.base)}</div>
      <div>Multiplier: x{format_price(result.multiplier)}</div>
      <div>Discount: -{display_price(result.discount)}</div>
      <hr>
      <strong>Total price: {display_price(result.total)}</strong>
    </div>
    """)


def booking_price_calendar_view(request, room_id):
    room = get_object_or_404(Room, id=room_id)

    check_in = request.GET.get("check_in")
    check_out = request.GET.get("check_out")

    parsed_check_in = safe_parse_date(value=check_in)
    parsed_check_out = safe_parse_date(value=check_out)

    start_date = parsed_check_in or date.today()

    booked_ranges = get_booked_ranges(room=room)

    calendar = get_price_calendar(
        room=room,
        start_date=start_date,
        days=CALENDAR_DAYS,
        booked_ranges=booked_ranges
    )

    context = {
        "calendar": calendar,
        "selected_check_in": parsed_check_in,
        "selected_check_out": parsed_check_out,
        "booked_ranges": booked_ranges,
        "currency": get_currency_symbol(),
    }

    return render(
        request=request,
        template_name="apps/booking/includes/price_calendar.html",
        context=context
    )


@login_required
def user_cancel_booking_view(request, booking_id):
    if request.method != "POST":
        return HttpResponseBadRequest()

    booking = get_object_or_404(
        Booking,
        id=booking_id,
        user=request.user
    )

    try:
        BookingService.change_status(
            booking=booking,
            new_status=Booking.Status.CANCELLED,
            by_system=False,
            changed_by=request.user
        )
    except ValueError:
        return HttpResponseBadRequest("Invalid status transition")

    return render(
        request=request,
        template_name="apps/users/partials/profile_booking_row.html",
        context={"booking": booking}
    )
