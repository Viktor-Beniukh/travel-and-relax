import pytest
from django.urls import reverse

from apps.destinations.models import Room


@pytest.mark.django_db
class TestGetHotelDetailView:

    def test_status_code(
        self,
        client,
        destination,
        hotel,
    ):
        url = reverse(
            "destinations:hotel_detail",
            args=[destination.slug, hotel.slug],
        )

        response = client.get(url)

        assert response.status_code == 200

    def test_correct_template(
        self,
        client,
        destination,
        hotel,
    ):
        url = reverse(
            "destinations:hotel_detail",
            args=[destination.slug, hotel.slug],
        )

        response = client.get(url)

        assert "apps/destinations/hotel_detail.html" in [
            template.name for template in response.templates
        ]

    def test_context_data(
        self,
        client,
        destination,
        hotel,
    ):
        url = reverse(
            "destinations:hotel_detail",
            args=[destination.slug, hotel.slug],
        )

        response = client.get(
            url,
            {
                "search": "Room",
                "available": "true",
                "price": "asc",
            },
        )

        assert response.context["hotel"] == hotel
        assert response.context["search_query"] == "Room"
        assert response.context["available"] == "true"
        assert response.context["price"] == "asc"

    def test_return_404_for_invalid_hotel_slug(
        self,
        client,
        destination,
    ):
        url = reverse(
            "destinations:hotel_detail",
            args=[destination.slug, "invalid-hotel"],
        )

        response = client.get(url)

        assert response.status_code == 404


@pytest.mark.django_db
class TestGetHotelRoomsView:

    def test_status_code(
        self,
        client,
        hotel,
    ):
        url = reverse(
            "destinations:hotel_rooms_block",
            args=[hotel.id],
        )

        response = client.get(url)

        assert response.status_code == 200

    def test_correct_template(
        self,
        client,
        hotel,
    ):
        url = reverse(
            "destinations:hotel_rooms_block",
            args=[hotel.id],
        )

        response = client.get(url)

        assert "apps/destinations/includes/hotel_rooms_block.html" in [
            template.name for template in response.templates
        ]

    def test_paginated_rooms(
        self,
        client,
        hotel,
    ):
        for index in range(5):
            Room.objects.create(
                name=f"Room {index}",
                slug=f"room-{index}",
                hotel=hotel,
                is_available=True,
                price_per_night=100,
                capacity=2,
            )

        url = reverse(
            "destinations:hotel_rooms_block",
            args=[hotel.id],
        )

        response = client.get(url)

        rooms = response.context["rooms"]

        assert len(rooms) == 3

    def test_second_page(
        self,
        client,
        hotel,
    ):
        for index in range(5):
            Room.objects.create(
                name=f"Room {index}",
                slug=f"room-{index}",
                hotel=hotel,
                is_available=True,
                price_per_night=100,
                capacity=2,
            )

        url = reverse(
            "destinations:hotel_rooms_block",
            args=[hotel.id],
        )

        response = client.get(
            url,
            {"page": 2},
        )

        rooms = response.context["rooms"]

        assert len(rooms) == 2

    def test_context_hotel(
        self,
        client,
        hotel,
    ):
        url = reverse(
            "destinations:hotel_rooms_block",
            args=[hotel.id],
        )

        response = client.get(url)

        assert response.context["hotel"] == hotel

    def test_return_404_for_invalid_hotel_id(
        self,
        client,
    ):
        url = reverse(
            "destinations:hotel_rooms_block",
            args=[999999],
        )

        response = client.get(url)

        assert response.status_code == 404
