import pytest

from django.urls import reverse

from apps.reviews.models import HotelReview


@pytest.mark.django_db
def test_reply_view_rejects_nested_review(
    client,
    user,
    hotel,
    reply_review
):
    client.force_login(user)

    url = reverse(
        "reviews:replies_block",
        args=[reply_review.id]
    )

    response = client.get(url)

    assert response.status_code == 404


@pytest.mark.django_db
def test_get_replies_view_success(
    client,
    user,
    hotel_review,
    reply_review
):
    client.force_login(user)

    url = reverse(
        "reviews:replies_block",
        args=[hotel_review.id]
    )

    response = client.get(url)

    assert response.status_code == 200
    assert response.context["review"] == hotel_review


@pytest.mark.django_db
def test_only_published_replies_returned(
    client,
    user,
    hotel_review
):
    HotelReview.objects.create(
        user=user,
        hotel=hotel_review.hotel,
        parent=hotel_review,
        is_published=True,
        comment="visible"
    )

    HotelReview.objects.create(
        user=user,
        hotel=hotel_review.hotel,
        parent=hotel_review,
        is_published=False,
        comment="hidden"
    )

    url = reverse(
        "reviews:replies_block",
        args=[hotel_review.id]
    )

    response = client.get(url)

    replies = response.context["replies"]

    assert len(replies) == 1


@pytest.mark.django_db
def test_replies_ordering(
    client,
    user,
    hotel_review
):
    r1 = HotelReview.objects.create(
        user=user,
        hotel=hotel_review.hotel,
        parent=hotel_review,
        is_published=True,
        comment="first"
    )

    r2 = HotelReview.objects.create(
        user=user,
        hotel=hotel_review.hotel,
        parent=hotel_review,
        is_published=True,
        comment="second"
    )

    url = reverse(
        "reviews:replies_block",
        args=[hotel_review.id]
    )

    response = client.get(url)

    replies = list(response.context["replies"])

    assert replies[0].id == r1.id
    assert replies[1].id == r2.id


@pytest.mark.django_db
def test_replies_pagination_limit(
    client,
    user,
    hotel_review
):
    for i in range(5):
        HotelReview.objects.create(
            user=user,
            hotel=hotel_review.hotel,
            parent=hotel_review,
            is_published=True
        )

    url = reverse(
        "reviews:replies_block",
        args=[hotel_review.id]
    )

    response = client.get(url)

    assert len(response.context["replies"]) == 3


@pytest.mark.django_db
def test_hx_url_is_present(
    client,
    user,
    hotel_review
):
    url = reverse(
        "reviews:replies_block",
        args=[hotel_review.id]
    )

    response = client.get(url)

    assert "hx_url" in response.context
    assert str(hotel_review.id) in response.context["hx_url"]
