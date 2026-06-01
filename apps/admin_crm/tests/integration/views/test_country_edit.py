import json
import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_country_edit_view_get(client, admin_user, country):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:country_edit",
            kwargs={"country_id": country.id},
        )
    )

    assert response.status_code == 200

    assert response.context["country"] == country
    assert "form" in response.context

    assert json.loads(response["HX-Trigger"]) == {
        "openCountryModal": True
    }


@pytest.mark.django_db
def test_country_edit_view_passes_search_query(
    client,
    admin_user,
    country,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:country_edit",
            kwargs={"country_id": country.id},
        ),
        {"search": "UA"},
    )

    assert response.context["country_query"] == "UA"


@pytest.mark.django_db
def test_country_edit_view_post_success(
    client,
    admin_user,
    country,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:country_edit",
            kwargs={"country_id": country.id},
        ),
        {
            "name": "New Ukraine",
            "code": "NEW",
        },
    )

    country.refresh_from_db()

    assert response.status_code == 200

    assert country.name == "New Ukraine"
    assert country.code == "NEW"

    assert json.loads(response["HX-Trigger"]) == {
        "countryUpdated": {
            "country_id": country.id,
            "code": "NEW",
        }
    }


@pytest.mark.django_db
def test_country_edit_view_invalid_form(
    client,
    admin_user,
    country,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:country_edit",
            kwargs={"country_id": country.id},
        ),
        {
            "name": "",
            "code": "",
        },
    )

    assert response.status_code == 200

    assert "form" in response.context
    assert response.context["form"].errors

    assert json.loads(response["HX-Trigger"]) == {
        "openCountryModal": True
    }


@pytest.mark.django_db
def test_country_edit_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:country_edit",
            kwargs={"country_id": 999999},
        )
    )

    assert response.status_code == 404
