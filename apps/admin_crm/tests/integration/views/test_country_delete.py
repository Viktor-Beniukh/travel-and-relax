import pytest

from django.urls import reverse

from apps.destinations.models import Country


@pytest.mark.django_db
def test_country_delete_view_success(client, admin_user, country):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:country_delete",
            kwargs={"country_id": country.id},
        )
    )

    assert response.status_code == 200
    assert not Country.objects.filter(id=country.id).exists()


@pytest.mark.django_db
def test_country_delete_view_not_found(client, admin_user):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:country_delete",
            kwargs={"country_id": 999999},
        )
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_country_delete_view_removes_only_target(client, admin_user):
    client.force_login(admin_user)

    country1 = Country.objects.create(name="UA", code="UA")
    country2 = Country.objects.create(name="PL", code="PL")

    client.post(
        reverse(
            "admin_crm:country_delete",
            kwargs={"country_id": country1.id},
        )
    )

    assert not Country.objects.filter(id=country1.id).exists()
    assert Country.objects.filter(id=country2.id).exists()


@pytest.mark.django_db
def test_country_delete_view_get_not_allowed(client, admin_user, country):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:country_delete",
            kwargs={"country_id": country.id},
        )
    )

    assert response.status_code in (405, 403)
