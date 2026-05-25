import pytest

from unittest.mock import patch

from django.urls import reverse

from apps.reviews.models import HotelReaction


@pytest.mark.django_db
def test_hotel_reaction_view_returns_200(
    client, user, hotel
):
    client.force_login(user)

    response = client.post(
        reverse("reviews:hotel_reaction", args=[hotel.id]),
        {"reaction": "like"}
    )

    assert response.status_code == 200


def test_hotel_reaction_view_uses_template(
    client, user, hotel
):
    client.force_login(user)

    response = client.post(
        reverse("reviews:hotel_reaction", args=[hotel.id]),
        {"reaction": "like"}
    )

    assert "apps/reviews/includes/hotel_reactions.html" in [
        t.name for t in response.templates
    ]


@pytest.mark.django_db
def test_hotel_reaction_view_creates_reaction(
    client, user, hotel
):
    client.force_login(user)

    client.post(
        reverse("reviews:hotel_reaction", args=[hotel.id]),
        {"reaction": "like"}
    )

    assert HotelReaction.objects.filter(
        user=user,
        hotel=hotel,
        is_like=True
    ).exists()


@pytest.mark.django_db
def test_hotel_reaction_view_context_contains_state(
    client, user, hotel
):
    client.force_login(user)

    response = client.post(
        reverse("reviews:hotel_reaction", args=[hotel.id]),
        {"reaction": "like"}
    )

    assert "likes_count" in response.context
    assert "dislikes_count" in response.context
    assert "user_reaction" in response.context
    assert response.context["hotel"] == hotel


@pytest.mark.django_db
def test_hotel_reaction_view_calls_service(
    client, user, hotel
):
    client.force_login(user)

    with patch(
        "apps.reviews.views.HotelReactionService.toggle"
    ) as mock_toggle:

        client.post(
            reverse("reviews:hotel_reaction", args=[hotel.id]),
            {"reaction": "like"}
        )

    mock_toggle.assert_called_once()
