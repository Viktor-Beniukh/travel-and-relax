import json
import pytest

from decimal import Decimal

from django.urls import reverse

from apps.destinations.models import Room


@pytest.mark.django_db
def test_room_create_view_success(
    client,
    admin_user,
    hotel,
    amenity_factory,
):
    amenity = amenity_factory()

    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:room_create"),
        {
            "name": "Suite",
            "hotel": hotel.id,
            "capacity": 3,
            "price_per_night": Decimal("100.00"),
            "description": "Nice room",
            "amenities": [amenity.id],
        }
    )

    assert response.status_code == 200

    assert json.loads(response["HX-Trigger"]) == {
        "roomCreated": True
    }

    room = Room.objects.get(name="Suite")

    assert room.hotel == hotel
    assert amenity in room.amenities.all()


@pytest.mark.django_db
def test_room_create_view_without_amenities(
    client,
    admin_user,
    hotel,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:room_create"),
        {
            "name": "Suite",
            "hotel": hotel.id,
            "capacity": 3,
            "price_per_night": Decimal("100.00"),
            "description": "Nice room",
        }
    )

    assert response.status_code == 200

    room = Room.objects.get(name="Suite")

    assert room.amenities.count() == 0


@pytest.mark.django_db
def test_room_create_view_invalid_form(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:room_create"),
        {
            "name": "Suite",
        }
    )

    assert response.status_code == 400

    assert "form" in response.context
    assert response.context["form"].errors
