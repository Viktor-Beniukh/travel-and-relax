import json
import pytest

from django.urls import reverse

from apps.pricing.models import RoomDiscount


@pytest.mark.django_db
def test_discount_create_view_invalid_form(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:discount_create"),
        {
            "name": "",
            "discount_type": "",
            "value": "",
            "room": "",
            "date_from": "",
            "date_to": "",
        },
    )

    assert response.status_code == 200
    assert "form" in response.context
    assert response.context["form"].errors


@pytest.mark.django_db
def test_discount_create_view_success(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:discount_create"),
        {
            "name": "Winter Sale",
            "discount_type": "percent",
            "value": 10,
            "room": room.id,
            "date_from": "2026-01-01",
            "date_to": "2026-01-10",
        },
    )

    assert response.status_code == 200

    discount = RoomDiscount.objects.get(name="Winter Sale")
    assert discount.room == room

    assert response.headers["HX-Trigger"] == json.dumps({
        "discountCreated": True
    })


@pytest.mark.django_db
def test_discount_create_view_resets_form_after_success(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:discount_create"),
        {
            "name": "Summer Deal",
            "discount_type": "percent",
            "value": 5,
            "room": room.id,
            "date_from": "2026-06-01",
            "date_to": "2026-06-10",
        },
    )

    assert response.status_code == 200

    # after success, you create new form
    form = response.context["form"]
    assert not form.is_bound


@pytest.mark.django_db
def test_discount_create_view_does_not_create_on_invalid(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:discount_create"),
        {
            "name": "",
            "discount_type": "",
            "value": -5,
            "room": "",
            "date_from": "",
            "date_to": "",
        },
    )

    assert response.status_code == 200
    assert RoomDiscount.objects.count() == 0
