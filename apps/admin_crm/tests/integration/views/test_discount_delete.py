import pytest

from django.urls import reverse

from apps.pricing.models import RoomDiscount


@pytest.mark.django_db
def test_discount_delete_view_success(
    client,
    admin_user,
    discount_percent,
):
    client.force_login(admin_user)

    discount_id = discount_percent.id

    response = client.post(
        reverse(
            "admin_crm:discount_delete",
            kwargs={"discount_id": discount_id},
        )
    )

    assert response.status_code == 200
    assert not RoomDiscount.objects.filter(id=discount_id).exists()


@pytest.mark.django_db
def test_discount_delete_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:discount_delete",
            kwargs={"discount_id": 999999},
        )
    )

    assert response.status_code == 404
