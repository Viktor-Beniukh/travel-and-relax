import json
import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_seasonal_price_edit_view_get(client, admin_user, seasonal):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:seasonal_edit",
            kwargs={"seasonal_id": seasonal.id},
        )
    )

    assert response.status_code == 200

    assert response.context["seasonal"] == seasonal
    assert "form" in response.context

    assert json.loads(response["HX-Trigger"]) == {
        "openSeasonalModal": True
    }


@pytest.mark.django_db
def test_seasonal_price_edit_view_post_success(
    client,
    admin_user,
    seasonal,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:seasonal_edit",
            kwargs={"seasonal_id": seasonal.id},
        ),
        {
            "name": "Summer Season",
            "price_multiplier": seasonal.price_multiplier,
            "date_from": seasonal.date_from,
            "date_to": seasonal.date_to,
        },
    )

    seasonal.refresh_from_db()

    assert response.status_code == 200

    assert seasonal.name == "Summer Season"

    assert json.loads(response["HX-Trigger"]) == {
        "seasonalUpdated": {
            "seasonal_id": seasonal.id,
        }
    }


@pytest.mark.django_db
def test_seasonal_price_edit_view_invalid_form(
    client,
    admin_user,
    seasonal,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:seasonal_edit",
            kwargs={"seasonal_id": seasonal.id},
        ),
        {
            "name": "",
            "date_from": "",
            "date_to": "",
        },
    )

    assert response.status_code == 200

    assert "form" in response.context
    assert response.context["form"].errors

    assert json.loads(response["HX-Trigger"]) == {
        "openSeasonalModal": True
    }


@pytest.mark.django_db
def test_seasonal_price_edit_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:seasonal_edit",
            kwargs={"seasonal_id": 999999},
        )
    )

    assert response.status_code == 404
