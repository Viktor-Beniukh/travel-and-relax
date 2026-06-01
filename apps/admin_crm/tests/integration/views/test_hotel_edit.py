import json
import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_hotel_edit_view_get(
    client,
    admin_user,
    hotel,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:hotel_edit",
            kwargs={"hotel_id": hotel.id},
        )
    )

    assert response.status_code == 200

    assert response.context["hotel"] == hotel
    assert "hotel_form" in response.context


@pytest.mark.django_db
def test_hotel_edit_view_post_success(
    client,
    admin_user,
    hotel,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:hotel_edit",
            kwargs={"hotel_id": hotel.id},
        ),
        {
            "name": "Updated Hotel",
            "address": hotel.address,
            "destination": hotel.destination.id,
            "stars": hotel.stars,
            "description": "Updated description",
        }
    )

    hotel.refresh_from_db()

    assert response.status_code == 200

    assert hotel.name == "Updated Hotel"
    assert hotel.description == "Updated description"

    assert "HX-Trigger" in response

    assert json.loads(response["HX-Trigger"]) == {
        "hotelSaved": True
    }


@pytest.mark.django_db
def test_hotel_edit_view_invalid_form(
    client,
    admin_user,
    hotel,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:hotel_edit",
            kwargs={"hotel_id": hotel.id},
        ),
        {
            "name": "",
        }
    )

    assert response.status_code == 200

    assert "hotel_form" in response.context
    assert response.context["hotel_form"].errors


@pytest.mark.django_db
def test_hotel_edit_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:hotel_edit",
            kwargs={"hotel_id": 999999},
        )
    )

    assert response.status_code == 404
