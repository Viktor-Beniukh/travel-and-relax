import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_toggle_destination_is_popular(
    client,
    admin_user,
    destination,
):
    client.force_login(admin_user)

    destination.is_popular = False
    destination.save()

    response = client.get(
        reverse(
            "admin_crm:destination_toggle",
            kwargs={
                "destination_id": destination.id,
                "field": "is_popular",
            },
        )
    )

    destination.refresh_from_db()

    assert response.status_code == 200
    assert destination.is_popular is True


@pytest.mark.django_db
def test_toggle_destination_is_active(
    client,
    admin_user,
    destination,
):
    client.force_login(admin_user)

    destination.is_active = True
    destination.save()

    response = client.get(
        reverse(
            "admin_crm:destination_toggle",
            kwargs={
                "destination_id": destination.id,
                "field": "is_active",
            },
        )
    )

    destination.refresh_from_db()

    assert response.status_code == 200
    assert destination.is_active is False


@pytest.mark.django_db
def test_toggle_destination_field_invalid_field(
    client,
    admin_user,
    destination,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:destination_toggle",
            kwargs={
                "destination_id": destination.id,
                "field": "name",
            },
        )
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_toggle_destination_field_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:destination_toggle",
            kwargs={
                "destination_id": 999999,
                "field": "is_active",
            },
        )
    )

    assert response.status_code == 404
