import pytest

from django.urls import reverse

from apps.reviews.models import HotelReview


@pytest.mark.django_db
def test_get_hotel_reviews_view_returns_200(
    client,
    hotel,
    hotel_review
):
    url = reverse(
        "reviews:hotel_review_block",
        args=[hotel.id]
    )

    response = client.get(url)

    assert response.status_code == 200
    assert response.context is not None
    assert response.context["hotel"] == hotel


@pytest.mark.django_db
def test_only_published_reviews_are_returned(
    client,
    hotel,
    user
):
    HotelReview.objects.create(
        user=user,
        hotel=hotel,
        rating=5,
        is_published=True
    )

    HotelReview.objects.create(
        user=user,
        hotel=hotel,
        rating=1,
        is_published=False
    )

    url = reverse(
        "reviews:hotel_review_block",
        args=[hotel.id]
    )

    response = client.get(url)

    reviews = response.context["reviews"]

    assert len(reviews) == 1


@pytest.mark.django_db
def test_replies_are_excluded_from_hotel_reviews(
    client,
    hotel,
    user,
    hotel_review,
    reply_review
):
    url = reverse(
        "reviews:hotel_review_block",
        args=[hotel.id]
    )

    response = client.get(url)

    reviews = response.context["reviews"]

    for review in reviews:
        assert review.parent is None


@pytest.mark.django_db
def test_reviews_pagination_limit(
    client,
    hotel,
    user
):
    for i in range(10):
        HotelReview.objects.create(
            user=user,
            hotel=hotel,
            rating=5,
            is_published=True
        )

    url = reverse(
        "reviews:hotel_review_block",
        args=[hotel.id]
    )

    response = client.get(url)

    reviews = response.context["reviews"]

    assert len(reviews) == 5


def test_reviews_second_page(
    client,
    hotel
):
    url = reverse(
        "reviews:hotel_review_block",
        args=[hotel.id]
    )

    response = client.get(url + "?page=2")

    assert response.status_code == 200
