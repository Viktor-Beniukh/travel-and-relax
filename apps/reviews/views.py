import json

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Prefetch
from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404
from django.urls import reverse
from django.views.decorators.http import require_POST

from apps.booking.models import Booking
from apps.destinations.models import Hotel
from apps.reviews.forms import HotelReviewForm
from apps.reviews.models import HotelReview, HotelReaction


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


def get_hotel_reviews_view(request, hotel_id: int):
    hotel = get_object_or_404(Hotel, id=hotel_id)

    reviews_queryset = (
        HotelReview.objects
        .filter(
            hotel=hotel,
            is_published=True,
            parent__isnull=True,
        )
        .select_related("user", "user__profile")
        .order_by("-created_at")
    )

    paginator = Paginator(reviews_queryset, 5)

    page_number = request.GET.get("page")

    reviews = paginator.get_page(page_number)

    return render(
        request=request,
        template_name="apps/reviews/includes/hotel_reviews_block.html",
        context={
            "reviews": reviews,
            "hotel": hotel,
        }
    )


def get_review_replies_view(request, review_id):
    review = get_object_or_404(
        HotelReview,
        id=review_id,
        parent__isnull=True
    )

    replies_queryset = (
        HotelReview.objects
        .filter(
            parent=review,
            is_published=True
        )
        .select_related("user", "user__profile")
        .order_by("created_at")
    )

    paginator = Paginator(replies_queryset, 3)

    page_number = request.GET.get("page")

    page = paginator.get_page(page_number)

    context = {
        "review": review,
        "replies": page.object_list,
        "page": page,

        # load more
        "hx_url": reverse(
            "reviews:replies_block",
            args=[review.id]
        ),
    }

    return render(
        request=request,
        template_name="apps/reviews/partials/review_replies_block.html",
        context=context
    )


@login_required
@require_POST
def hotel_reaction_view(request, hotel_id):
    hotel = get_object_or_404(Hotel, id=hotel_id)

    reaction_type = request.POST.get("reaction")

    is_like = reaction_type == "like"

    reaction = HotelReaction.objects.filter(
        user=request.user,
        hotel=hotel
    ).first()

    # no reaction -> create
    if reaction is None:
        HotelReaction.objects.create(
            user=request.user,
            hotel=hotel,
            is_like=is_like
        )

    else:
        # same reaction -> remove
        if reaction.is_like == is_like:
            reaction.delete()

        # switch reaction
        else:
            reaction.is_like = is_like
            reaction.save(update_fields=["is_like"])

    likes_count = hotel.reactions.filter(is_like=True).count()
    dislikes_count = hotel.reactions.filter(is_like=False).count()

    user_reaction = (
        hotel.reactions
        .filter(user=request.user)
        .first()
    )

    return render(
        request=request,
        template_name="apps/reviews/includes/hotel_reactions.html",
        context={
            "hotel": hotel,
            "likes_count": likes_count,
            "dislikes_count": dislikes_count,
            "user_reaction": user_reaction,
        }
    )
