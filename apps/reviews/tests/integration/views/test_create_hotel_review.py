import pytest

from django.urls import reverse
from django.utils import timezone

from apps.reviews.models import HotelReview


@pytest.mark.django_db
def test_create_review_requires_login(
    client, booking
):
    url = reverse(
        "reviews:review_create",
        args=[booking.id]
    )

    response = client.get(url)

    assert response.status_code == 302


@pytest.mark.django_db
def test_cannot_review_booking(
    client,
    user,
    booking_user
):
    client.force_login(user)

    booking_user.review_opened_at = None
    booking_user.save(
        update_fields=["review_opened_at"]
    )

    url = reverse(
        "reviews:review_create",
        args=[booking_user.id]
    )

    response = client.get(url)

    assert response.status_code == 200
    assert b"You cannot review" in response.content


@pytest.mark.django_db
def test_get_review_form(
    client,
    user,
    booking_complete
):
    client.force_login(user)

    booking_complete.review_opened_at = timezone.now()
    booking_complete.save(
        update_fields=["review_opened_at"]
    )

    url = reverse(
        "reviews:review_create",
        args=[booking_complete.id]
    )

    response = client.get(url)

    assert response.status_code == 200
    assert "form" in response.context


@pytest.mark.django_db
def test_post_creates_review(
    client,
    user,
    booking_complete
):
    client.force_login(user)

    booking_complete.review_opened_at = timezone.now()
    booking_complete.save(update_fields=["review_opened_at"])

    url = reverse(
        "reviews:review_create",
        args=[booking_complete.id]
    )

    response = client.post(
        url,
        data={
            "rating": 5,
            "comment": "Excellent"
        }
    )

    assert response.status_code == 200

    review = HotelReview.objects.get(
        booking=booking_complete
    )

    assert review.user == user
