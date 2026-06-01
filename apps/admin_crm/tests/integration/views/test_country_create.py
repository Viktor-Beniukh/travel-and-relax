import pytest

from django.urls import reverse

from apps.destinations.models import Country


@pytest.mark.django_db
def test_country_create_view_success(client, admin_user):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:country_create"),
        {
            "name": "Ukraine",
            "code": "UA",
        }
    )

    assert response.status_code == 200

    assert Country.objects.filter(
        name="Ukraine",
        code="UA"
    ).exists()


@pytest.mark.django_db
def test_country_create_view_invalid_data(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:country_create"),
        {
            "name": "",
            "code": "",
        }
    )

    assert response.status_code == 400

    assert "country_form" in response.context
    assert response.context["country_form"].errors

    assert Country.objects.count() == 0


@pytest.mark.django_db
def test_country_create_view_duplicate_code(
    client,
    admin_user,
    country,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:country_create"),
        {
            "name": "Another Ukraine",
            "code": country.code,
        }
    )

    assert response.status_code == 400
