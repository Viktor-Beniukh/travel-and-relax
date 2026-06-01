import pytest

from decimal import Decimal

from django.urls import reverse


@pytest.mark.django_db
def test_seasonal_price_multiplier_display_edit_form_view(
    client,
    admin_user,
    seasonal,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:seasonal_multiplier_edit_form",
            kwargs={"seasonal_id": seasonal.id},
        )
    )

    assert response.status_code == 200
    assert response.context["seasonal"] == seasonal


@pytest.mark.django_db
def test_seasonal_price_multiplier_update_view_success(
    client,
    admin_user,
    seasonal,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:seasonal_multiplier_update",
            kwargs={"seasonal_id": seasonal.id},
        ),
        {"price_multiplier": "1.70"},
    )

    assert response.status_code == 200

    seasonal.refresh_from_db()

    assert seasonal.price_multiplier == Decimal("1.70")
    assert "seasonal" in response.context


@pytest.mark.django_db
def test_seasonal_price_multiplier_update_view_empty_value(
    client,
    admin_user,
    seasonal,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:seasonal_multiplier_update",
            kwargs={"seasonal_id": seasonal.id},
        ),
        {"price_multiplier": ""},
    )

    assert response.status_code == 200
    assert response.context["error"] == "Price multiplier is required"
    assert response.context["submitted_value"] == ""


@pytest.mark.django_db
def test_seasonal_price_multiplier_update_view_negative_value(
    client,
    admin_user,
    seasonal,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:seasonal_multiplier_update",
            kwargs={"seasonal_id": seasonal.id},
        ),
        {"price_multiplier": "-1.0"},
    )

    assert response.status_code == 200

    seasonal.refresh_from_db()
    assert seasonal.price_multiplier != Decimal("-1.0")

    assert response.context["error"] == "Ensure this value is greater than or equal to 0.1."


@pytest.mark.django_db
def test_seasonal_price_multiplier_update_view_greater_value(
    client,
    admin_user,
    seasonal,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:seasonal_multiplier_update",
            kwargs={"seasonal_id": seasonal.id},
        ),
        {"price_multiplier": "6.0"},
    )

    assert response.status_code == 200

    seasonal.refresh_from_db()
    assert seasonal.price_multiplier != Decimal("6.0")

    assert response.context["error"] == "Ensure this value is less than or equal to 5.0."


@pytest.mark.django_db
def test_seasonal_price_multiplier_update_view_invalid_format(
    client,
    admin_user,
    seasonal,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:seasonal_multiplier_update",
            kwargs={"seasonal_id": seasonal.id},
        ),
        {"price_multiplier": "abc"},
    )

    assert response.status_code == 200

    seasonal.refresh_from_db()

    assert response.context["error"] == "Invalid price multiplier. Please enter a valid number."
