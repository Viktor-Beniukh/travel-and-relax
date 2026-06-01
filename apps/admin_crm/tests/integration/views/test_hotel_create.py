import json
import pytest

from django.urls import reverse

from apps.destinations.models import Hotel


@pytest.mark.django_db
def test_hotel_create_view_success(
    client,
    admin_user,
    destination,
    amenity_factory,
):
    amenity = amenity_factory()

    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:hotel_create"),
        {
            "name": "Hilton",
            "address": "Main Street 1",
            "destination": destination.id,
            "description": "Nice hotel",
            "amenities": [amenity.id],
        }
    )

    assert response.status_code == 200

    assert json.loads(response["HX-Trigger"]) == {
        "hotelCreated": True
    }

    hotel = Hotel.objects.get(name="Hilton")

    assert hotel.address == "Main Street 1"
    assert hotel.destination == destination
    assert amenity in hotel.amenities.all()


@pytest.mark.django_db
def test_hotel_create_view_without_amenities(
    client,
    admin_user,
    destination,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:hotel_create"),
        {
            "name": "Hilton",
            "address": "Main Street 1",
            "destination": destination.id,
            "description": "Nice hotel",
        }
    )

    assert response.status_code == 200

    hotel = Hotel.objects.get(name="Hilton")

    assert hotel.amenities.count() == 0


@pytest.mark.django_db
def test_hotel_create_view_invalid_form(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:hotel_create"),
        {
            "name": "",
        }
    )

    assert response.status_code == 400

    assert "form" in response.context
    assert response.context["form"].errors
