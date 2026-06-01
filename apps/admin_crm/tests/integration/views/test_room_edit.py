import json
import pytest

from decimal import Decimal

from django.urls import reverse


@pytest.mark.django_db
def test_room_edit_view_get(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:room_edit",
            kwargs={"room_id": room.id},
        )
    )

    assert response.status_code == 200

    assert response.context["room"] == room
    assert "room_form" in response.context


@pytest.mark.django_db
def test_room_edit_view_post_success(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_edit",
            kwargs={"room_id": room.id},
        ),
        {
            "name": "Updated Room",
            "hotel": room.hotel.id,
            "capacity": 3,
            "price_per_night": Decimal("100.00"),
            "description": "Updated room",
        }
    )

    room.refresh_from_db()

    assert response.status_code == 200

    assert room.name == "Updated Room"
    assert room.description == "Updated room"

    assert "HX-Trigger" in response

    assert json.loads(response["HX-Trigger"]) == {
        "roomSaved": True
    }


@pytest.mark.django_db
def test_room_edit_view_invalid_form(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_edit",
            kwargs={"room_id": room.id},
        ),
        {
            "name": "",
        }
    )

    assert response.status_code == 200

    assert "room_form" in response.context
    assert response.context["room_form"].errors


@pytest.mark.django_db
def test_room_edit_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:room_edit",
            kwargs={"room_id": 999999},
        )
    )

    assert response.status_code == 404
