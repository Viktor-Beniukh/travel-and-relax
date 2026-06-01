import json
from datetime import date
from decimal import Decimal

import pytest

from django.urls import reverse

from apps.pricing.models import SeasonalPrice


@pytest.mark.django_db
def test_seasonal_price_create_view_invalid_form(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:seasonal_create"),
        {
            "name": "",
            "price_multiplier": "",
            "room": "",
            "date_from": date(2026, 7, 1),
            "date_to": date(2026, 8, 30),
        },
    )

    assert response.status_code == 200
    assert "form" in response.context
    assert response.context["form"].errors


@pytest.mark.django_db
def test_seasonal_price_create_view_success(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:seasonal_create"),
        {
            "name": "Summer Season",
            "price_multiplier": Decimal("1.2"),
            "room": room.id,
            "date_from": date(2026, 7, 1),
            "date_to": date(2026, 8, 30),
        },
    )

    assert response.status_code == 200

    seasonal = SeasonalPrice.objects.get(name="Summer Season")
    assert seasonal.room == room

    assert response.headers["HX-Trigger"] == json.dumps({
        "seasonalCreated": True
    })


@pytest.mark.django_db
def test_seasonal_price_create_view_resets_form_after_success(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:seasonal_create"),
        {
            "name": "Summer Season",
            "price_multiplier": Decimal("1.2"),
            "room": room.id,
            "date_from": date(2026, 7, 1),
            "date_to": date(2026, 8, 30),
        },
    )

    assert response.status_code == 200

    # after success, you create new form
    form = response.context["form"]
    assert not form.is_bound


@pytest.mark.django_db
def test_seasonal_price_create_view_does_not_create_on_invalid(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:seasonal_create"),
        {
            "name": "Summer Season",
            "price_multiplier": Decimal("1.2"),
            "room": "",
            "date_from": "",
            "date_to": "",
        },
    )

    assert response.status_code == 200
    assert SeasonalPrice.objects.count() == 0
