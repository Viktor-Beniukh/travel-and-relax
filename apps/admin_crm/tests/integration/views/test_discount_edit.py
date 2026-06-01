import json
import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_discount_edit_view_get(client, admin_user, discount_percent):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:discount_edit",
            kwargs={"discount_id": discount_percent.id},
        )
    )

    assert response.status_code == 200

    assert response.context["discount"] == discount_percent
    assert "form" in response.context

    assert json.loads(response["HX-Trigger"]) == {
        "openDiscountModal": True
    }


@pytest.mark.django_db
def test_discount_edit_view_post_success(
    client,
    admin_user,
    discount_percent,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:discount_edit",
            kwargs={"discount_id": discount_percent.id},
        ),
        {
            "name": "Summer Deal",
            "discount_type": discount_percent.discount_type,
            "value": discount_percent.value
        },
    )

    discount_percent.refresh_from_db()

    assert response.status_code == 200

    assert discount_percent.name == "Summer Deal"

    assert json.loads(response["HX-Trigger"]) == {
        "discountUpdated": {
            "discount_id": discount_percent.id,
        }
    }


@pytest.mark.django_db
def test_discount_edit_view_invalid_form(
    client,
    admin_user,
    discount_percent,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:discount_edit",
            kwargs={"discount_id": discount_percent.id},
        ),
        {
            "name": "",
        },
    )

    assert response.status_code == 200

    assert "form" in response.context
    assert response.context["form"].errors

    assert json.loads(response["HX-Trigger"]) == {
        "openDiscountModal": True
    }


@pytest.mark.django_db
def test_discount_edit_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:discount_edit",
            kwargs={"discount_id": 999999},
        )
    )

    assert response.status_code == 404
