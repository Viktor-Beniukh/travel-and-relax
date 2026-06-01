from decimal import Decimal

import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_room_price_display_edit_form_view(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:room_price_edit_form",
            kwargs={"room_id": room.id},
        )
    )

    assert response.status_code == 200
    assert response.context["room"] == room


@pytest.mark.django_db
def test_room_price_update_view_success(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_price_update",
            kwargs={"room_id": room.id},
        ),
        {"price_per_night": "150.50"},
    )

    assert response.status_code == 200

    room.refresh_from_db()

    assert room.price_per_night == Decimal("150.50")
    assert "currency" in response.context


@pytest.mark.django_db
def test_room_price_update_view_empty_value(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_price_update",
            kwargs={"room_id": room.id},
        ),
        {"price_per_night": ""},
    )

    assert response.status_code == 200
    assert response.context["error"] == "Price is required"
    assert response.context["submitted_value"] == ""


@pytest.mark.django_db
def test_room_price_update_view_negative_value(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_price_update",
            kwargs={"room_id": room.id},
        ),
        {"price_per_night": "-10"},
    )

    assert response.status_code == 200

    room.refresh_from_db()
    assert room.price_per_night != Decimal("-10")

    assert response.context["error"] == "Price must be positive"


@pytest.mark.django_db
def test_room_price_update_view_invalid_format(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_price_update",
            kwargs={"room_id": room.id},
        ),
        {"price_per_night": "abc"},
    )

    assert response.status_code == 200

    room.refresh_from_db()

    assert response.context["error"] == "Invalid price. Please enter a valid positive number."
