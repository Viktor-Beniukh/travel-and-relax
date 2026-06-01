import pytest

from decimal import Decimal

from django.urls import reverse


@pytest.mark.django_db
def test_discount_value_display_edit_form_view(
    client,
    admin_user,
    discount_percent,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:discount_value_edit_form",
            kwargs={"discount_id": discount_percent.id},
        )
    )

    assert response.status_code == 200
    assert response.context["discount"] == discount_percent


@pytest.mark.django_db
def test_discount_value_update_view_success(
    client,
    admin_user,
    discount_percent,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:discount_value_update",
            kwargs={"discount_id": discount_percent.id},
        ),
        {"value": "10.50"},
    )

    assert response.status_code == 200

    discount_percent.refresh_from_db()

    assert discount_percent.value == Decimal("10.50")
    assert "currency" in response.context


@pytest.mark.django_db
def test_discount_value_update_view_empty_value(
    client,
    admin_user,
    discount_percent,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:discount_value_update",
            kwargs={"discount_id": discount_percent.id},
        ),
        {"value": ""},
    )

    assert response.status_code == 200
    assert response.context["error"] == "Value is required"
    assert response.context["submitted_value"] == ""


@pytest.mark.django_db
def test_discount_value_update_view_negative_value(
    client,
    admin_user,
    discount_percent,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:discount_value_update",
            kwargs={"discount_id": discount_percent.id},
        ),
        {"value": "-10"},
    )

    assert response.status_code == 200

    discount_percent.refresh_from_db()
    assert discount_percent.value != Decimal("-10")

    assert response.context["error"] == "Value must be positive"


@pytest.mark.django_db
def test_discount_value_update_view_invalid_format(
    client,
    admin_user,
    discount_percent,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:discount_value_update",
            kwargs={"discount_id": discount_percent.id},
        ),
        {"value": "abc"},
    )

    assert response.status_code == 200

    discount_percent.refresh_from_db()

    assert response.context["error"] == "Invalid value. Please enter a valid positive number."
