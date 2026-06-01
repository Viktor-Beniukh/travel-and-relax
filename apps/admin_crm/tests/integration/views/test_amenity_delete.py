import pytest

from django.urls import reverse

from apps.destinations.models import Amenity


@pytest.mark.django_db
def test_amenity_delete_view_success(client, admin_user, amenity_factory):
    amenity = amenity_factory()

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:amenity_delete",
            kwargs={"amenity_id": amenity.id},
        )
    )

    assert response.status_code == 200
    assert not Amenity.objects.filter(id=amenity.id).exists()


@pytest.mark.django_db
def test_amenity_delete_view_not_found(client, admin_user):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:amenity_delete",
            kwargs={"amenity_id": 999999},
        )
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_amenity_delete_view_removes_only_target(client, admin_user):
    client.force_login(admin_user)

    amenity1 = Amenity.objects.create(name="WiFi", icon="wifi")
    amenity2 = Amenity.objects.create(name="Pool", icon="pool")

    client.post(
        reverse(
            "admin_crm:amenity_delete",
            kwargs={"amenity_id": amenity1.id},
        )
    )

    assert not Amenity.objects.filter(id=amenity1.id).exists()
    assert Amenity.objects.filter(id=amenity2.id).exists()


@pytest.mark.django_db
def test_amenity_delete_view_get_not_allowed(
    client,
    admin_user,
    amenity_factory
):
    amenity = amenity_factory()

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:amenity_delete",
            kwargs={"amenity_id": amenity.id},
        )
    )

    assert response.status_code in (405, 403)
