import pytest

from django.urls import reverse

from apps.destinations.models import Amenity


@pytest.mark.django_db
def test_amenity_create_view_success(client, admin_user):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:amenity_create"),
        {
            "name": "WiFi",
            "icon": "wifi",
        }
    )

    assert response.status_code == 200

    assert Amenity.objects.filter(
        name="WiFi",
        icon="wifi"
    ).exists()


@pytest.mark.django_db
def test_amenity_create_view_invalid_data(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:amenity_create"),
        {
            "name": "",
        }
    )

    assert response.status_code == 400

    assert "amenity_form" in response.context
    assert response.context["amenity_form"].errors

    assert Amenity.objects.count() == 0


@pytest.mark.django_db
def test_amenity_create_view_duplicate_name(
    client,
    admin_user,
):
    Amenity.objects.create(
        name="WiFi",
        icon="wifi",
    )

    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:amenity_create"),
        {
            "name": "WiFi",
        }
    )

    assert response.status_code == 400
