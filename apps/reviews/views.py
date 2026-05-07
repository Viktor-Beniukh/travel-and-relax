import json

from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404

from apps.booking.models import Booking
from apps.reviews.forms import HotelReviewForm


@login_required
def create_hotel_review_view(request, booking_id):
    booking = get_object_or_404(
        Booking,
        id=booking_id,
        user=request.user
    )

    if not booking.can_review():
        return HttpResponse("You cannot review this booking yet", status=200)

    if request.method == "POST":
        form = HotelReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.booking = booking
            review.hotel = booking.room.hotel

            review.save()

            html = render(
                request=request,
                template_name="apps/users/partials/profile_booking_row.html",
                context={"booking": booking}
            ).content.decode("utf-8")

            response = HttpResponse(html)

            response["HX-Trigger"] = json.dumps({
                "reviewHotelCreated": True,
                "showHotelReviewToast": {
                    "message": "Your review has been submitted successfully 🎉",
                    "type": "info"
                }
            })
            return response
    else:
        form = HotelReviewForm()

    return render(
        request=request,
        template_name="apps/reviews/partials/hotel_review_form.html",
        context={"form": form, "booking": booking}
    )
