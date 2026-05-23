import pytest

from django.urls import reverse

from apps.destinations.models import Destination


@pytest.mark.django_db
class TestGetAllDestinationsView:

    def test_status_code(
        self,
        client,
    ):
        url = reverse("destinations:destination_list")

        response = client.get(url)

        assert response.status_code == 200

    def test_use_correct_template(
        self,
        client,
    ):
        url = reverse("destinations:destination_list")

        response = client.get(url)

        assert "apps/destinations/destination_list.html" in [
            template.name for template in response.templates
        ]

    def test_context_contains_filters(
        self,
        client,
        country,
    ):
        url = reverse("destinations:destination_list")

        response = client.get(
            url,
            {
                "search": "Bukovel",
                "country": country.id,
            }
        )

        assert response.context["search_query"] == "Bukovel"
        assert response.context["selected_country"] == str(country.id)
        assert country in response.context["countries"]


@pytest.mark.django_db
class TestGetBlockDestinationsView:

    def test_status_code(
        self,
        client,
    ):
        url = reverse("destinations:destinations_block")

        response = client.get(url)

        assert response.status_code == 200

    def test_return_paginated_destinations(
        self,
        client,
        country,
    ):
        for index in range(5):
            Destination.objects.create(
                name=f"Destination {index}",
                slug=f"destination-{index}",
                country=country,
                is_active=True,
            )

        url = reverse("destinations:destinations_block")

        response = client.get(url)

        destinations = response.context["destinations"]

        assert len(destinations) == 3

    def test_second_page(
        self,
        client,
        country,
    ):
        for index in range(5):
            Destination.objects.create(
                name=f"Destination {index}",
                slug=f"destination-{index}",
                country=country,
                is_active=True,
            )

        url = reverse("destinations:destinations_block")

        response = client.get(url, {"page": 2})

        destinations = response.context["destinations"]

        assert len(destinations) == 2

    def test_correct_template(
        self,
        client,
    ):
        url = reverse("destinations:destinations_block")

        response = client.get(url)

        assert "apps/destinations/includes/destination_block.html" in [
            template.name for template in response.templates
        ]
