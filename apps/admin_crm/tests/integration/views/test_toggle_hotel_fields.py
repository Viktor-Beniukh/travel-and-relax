import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_toggle_hotel_is_active(
    client,
    admin_user,
    hotel,
):
    client.force_login(admin_user)

    hotel.is_active = True
    hotel.save()

    response = client.get(
        reverse(
            "admin_crm:hotel_toggle",
            kwargs={
                "hotel_id": hotel.id,
                "field": "is_active",
            },
        )
    )

    hotel.refresh_from_db()

    assert response.status_code == 200
    assert hotel.is_active is False


@pytest.mark.django_db
def test_toggle_hotel_field_invalid_field(
    client,
    admin_user,
    hotel,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:hotel_toggle",
            kwargs={
                "hotel_id": hotel.id,
                "field": "name",
            },
        )
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_toggle_hotel_field_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:hotel_toggle",
            kwargs={
                "hotel_id": 999999,
                "field": "is_active",
            },
        )
    )

    assert response.status_code == 404
