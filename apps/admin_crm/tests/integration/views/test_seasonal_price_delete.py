import pytest

from django.urls import reverse

from apps.pricing.models import SeasonalPrice


@pytest.mark.django_db
def test_seasonal_price_delete_view_success(
    client,
    admin_user,
    seasonal,
):
    client.force_login(admin_user)

    seasonal_id = seasonal.id

    response = client.post(
        reverse(
            "admin_crm:seasonal_delete",
            kwargs={"seasonal_id": seasonal_id},
        )
    )

    assert response.status_code == 200
    assert not SeasonalPrice.objects.filter(id=seasonal_id).exists()


@pytest.mark.django_db
def test_seasonal_price_delete_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:seasonal_delete",
            kwargs={"seasonal_id": 999999},
        )
    )

    assert response.status_code == 404
