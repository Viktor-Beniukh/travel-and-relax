import pytest
from django.db import IntegrityError

from apps.reviews.models import HotelReaction


@pytest.mark.django_db
def test_reaction_str(hotel_reaction):
    assert str(hotel_reaction) == (
        f"Reaction ({hotel_reaction.user} - {hotel_reaction.hotel}):"
        f"{hotel_reaction.is_like}"
    )


@pytest.mark.django_db
def test_user_can_have_only_one_reaction_per_hotel(
    user,
    hotel
):
    HotelReaction.objects.create(
        user=user,
        hotel=hotel,
        is_like=True
    )

    with pytest.raises(IntegrityError):
        HotelReaction.objects.create(
            user=user,
            hotel=hotel,
            is_like=False
        )
