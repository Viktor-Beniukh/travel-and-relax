import pytest

from django.urls import reverse

from apps.destinations.models import Hotel


@pytest.mark.django_db
def test_hotel_delete_view_success(
    client,
    admin_user,
    hotel,
):
    client.force_login(admin_user)

    hotel_id = hotel.id

    response = client.post(
        reverse(
            "admin_crm:hotel_delete",
            kwargs={"hotel_id": hotel_id},
        )
    )

    assert response.status_code == 200
    assert not Hotel.objects.filter(id=hotel_id).exists()


@pytest.mark.django_db
def test_hotel_delete_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:hotel_delete",
            kwargs={"hotel_id": 999999},
        )
    )

    assert response.status_code == 404
