import pytest
from django.urls import reverse

from apps.destinations.models import Hotel


@pytest.mark.django_db
class TestGetDestinationDetailView:

    def test_status_code(
        self,
        client,
        destination,
    ):
        url = reverse(
            "destinations:destination_detail",
            args=[destination.slug],
        )

        response = client.get(url)

        assert response.status_code == 200

    def test_correct_template(
        self,
        client,
        destination,
    ):
        url = reverse(
            "destinations:destination_detail",
            args=[destination.slug],
        )

        response = client.get(url)

        assert "apps/destinations/destination_detail.html" in [
            template.name for template in response.templates
        ]

    def test_context_data(
        self,
        client,
        destination,
    ):
        url = reverse(
            "destinations:destination_detail",
            args=[destination.slug],
        )

        response = client.get(
            url,
            {"search": "Hotel"},
        )

        assert response.context["destination"] == destination
        assert response.context["search_query"] == "Hotel"

    def test_return_404_for_invalid_slug(
        self,
        client,
    ):
        url = reverse(
            "destinations:destination_detail",
            args=["invalid-slug"],
        )

        response = client.get(url)

        assert response.status_code == 404


@pytest.mark.django_db
class TestGetDestinationHotelsView:

    def test_status_code(
        self,
        client,
        destination,
    ):
        url = reverse(
            "destinations:hotels_block",
            args=[destination.id],
        )

        response = client.get(url)

        assert response.status_code == 200

    def test_correct_template(
        self,
        client,
        destination,
    ):
        url = reverse(
            "destinations:hotels_block",
            args=[destination.id],
        )

        response = client.get(url)

        assert "apps/destinations/includes/hotels_block.html" in [
            template.name for template in response.templates
        ]

    def test_paginated_hotels(
        self,
        client,
        destination,
    ):
        for index in range(5):
            Hotel.objects.create(
                name=f"Hotel {index}",
                slug=f"hotel-{index}",
                destination=destination,
                is_active=True,
            )

        url = reverse(
            "destinations:hotels_block",
            args=[destination.id],
        )

        response = client.get(url)

        hotels = response.context["hotels"]

        assert len(hotels) == 3

    def test_second_page(
        self,
        client,
        destination,
    ):
        for index in range(5):
            Hotel.objects.create(
                name=f"Hotel {index}",
                slug=f"hotel-{index}",
                destination=destination,
                is_active=True,
            )

        url = reverse(
            "destinations:hotels_block",
            args=[destination.id],
        )

        response = client.get(
            url,
            {"page": 2},
        )

        hotels = response.context["hotels"]

        assert len(hotels) == 2

    def test_context_destination(
        self,
        client,
        destination,
    ):
        url = reverse(
            "destinations:hotels_block",
            args=[destination.id],
        )

        response = client.get(url)

        assert response.context["destination"] == destination

    def test_return_404_for_invalid_destination_id(
        self,
        client,
    ):
        url = reverse(
            "destinations:hotels_block",
            args=[999999],
        )

        response = client.get(url)

        assert response.status_code == 404
