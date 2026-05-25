import pytest

from apps.reviews.models import HotelReaction
from apps.reviews.services.reaction import HotelReactionService


@pytest.mark.django_db
def test_toggle_creates_reaction(user, hotel):
    result = HotelReactionService.toggle(
        user=user,
        hotel=hotel,
        is_like=True
    )

    reaction = HotelReaction.objects.get(
        user=user,
        hotel=hotel
    )

    assert reaction.is_like is True
    assert result is None


@pytest.mark.django_db
def test_toggle_deletes_same_reaction(user, hotel):
    HotelReaction.objects.create(
        user=user,
        hotel=hotel,
        is_like=True
    )

    result = HotelReactionService.toggle(
        user=user,
        hotel=hotel,
        is_like=True
    )

    assert not HotelReaction.objects.filter(
        user=user,
        hotel=hotel
    ).exists()

    assert result is None


@pytest.mark.django_db
def test_toggle_switches_reaction(user, hotel):
    HotelReaction.objects.create(
        user=user,
        hotel=hotel,
        is_like=True
    )

    result = HotelReactionService.toggle(
        user=user,
        hotel=hotel,
        is_like=False
    )

    reaction = HotelReaction.objects.get(
        user=user,
        hotel=hotel
    )

    assert reaction.is_like is False
    assert result == reaction


@pytest.mark.django_db
def test_toggle_is_idempotent_on_create(user, hotel):
    HotelReactionService.toggle(user, hotel, True)
    HotelReactionService.toggle(user, hotel, True)

    assert HotelReaction.objects.filter(
        user=user,
        hotel=hotel
    ).count() == 0
