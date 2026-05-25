import pytest

from unittest.mock import Mock

from apps.reviews.admin import ReviewAdmin, HotelReactionAdmin
from apps.reviews.models import HotelReview, HotelReaction


@pytest.mark.django_db
def test_is_reply_returns_false_for_root_review(
    rf, hotel_review, admin_user
):
    admin = ReviewAdmin(
        HotelReview,
        Mock()
    )

    assert admin.is_reply(hotel_review) is False


@pytest.mark.django_db
def test_is_reply_returns_true_for_reply(
    rf, reply_review, admin_user
):
    admin = ReviewAdmin(
        HotelReview,
        Mock()
    )

    assert admin.is_reply(reply_review) is True


@pytest.mark.django_db
def test_reaction_type_like(
    rf, hotel_reaction, admin_user
):
    admin = HotelReactionAdmin(
        HotelReaction,
        Mock()
    )

    assert (
        admin.reaction_type(hotel_reaction)
        == "👍 Like"
    )
