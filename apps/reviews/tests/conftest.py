import pytest

from apps.reviews.models import HotelReview, HotelReaction


@pytest.fixture
def hotel_review(db, booking_user, hotel, user):
    return HotelReview.objects.create(
        user=user,
        booking=booking_user,
        hotel=hotel,
        rating=5
    )


@pytest.fixture
def reply_review(
    db,
    user,
    hotel,
    hotel_review
):
    return HotelReview.objects.create(
        user=user,
        hotel=hotel,
        parent=hotel_review,
        comment="Reply"
    )


@pytest.fixture
def hotel_reaction(db, hotel, user):
    return HotelReaction.objects.create(
        user=user,
        hotel=hotel,
        is_like=True
    )
