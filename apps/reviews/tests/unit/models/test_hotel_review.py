import pytest

from django.core.exceptions import ValidationError

from apps.reviews.models import HotelReview


@pytest.mark.django_db
def test_review_str(hotel_review):
    assert str(hotel_review) == f"{hotel_review.user} - {hotel_review.rating}★"


def test_is_reply(hotel_review):
    assert hotel_review.is_reply() is False


def test_is_root(hotel_review):
    assert hotel_review.is_root() is True


@pytest.mark.django_db
def test_nested_replies_not_allowed(
    user,
    hotel,
    hotel_review,
    reply_review
):
    nested = HotelReview(
        user=user,
        hotel=hotel,
        parent=reply_review,
        comment="Nested reply"
    )

    with pytest.raises(ValidationError):
        nested.full_clean()


@pytest.mark.django_db
def test_save_calls_full_clean(
    user,
    hotel,
    hotel_review,
    reply_review
):
    nested = HotelReview(
        user=user,
        hotel=hotel,
        parent=reply_review,
        comment="Nested reply"
    )

    with pytest.raises(ValidationError):
        nested.save()
