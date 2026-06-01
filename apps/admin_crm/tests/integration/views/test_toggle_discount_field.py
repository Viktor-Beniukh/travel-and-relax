import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_toggle_discount_is_active(
    client,
    admin_user,
    discount_percent,
):
    client.force_login(admin_user)

    discount_percent.is_active = True
    discount_percent.save()

    response = client.get(
        reverse(
            "admin_crm:discount_toggle",
            kwargs={
                "discount_id": discount_percent.id,
                "field": "is_active",
            },
        )
    )

    discount_percent.refresh_from_db()

    assert response.status_code == 200
    assert discount_percent.is_active is False


@pytest.mark.django_db
def test_toggle_discount_field_invalid_field(
    client,
    admin_user,
    discount_percent,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:discount_toggle",
            kwargs={
                "discount_id": discount_percent.id,
                "field": "name",
            },
        )
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_toggle_discount_field_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:discount_toggle",
            kwargs={
                "discount_id": 999999,
                "field": "is_active",
            },
        )
    )

    assert response.status_code == 404
