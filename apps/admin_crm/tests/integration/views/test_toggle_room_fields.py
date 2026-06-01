import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_toggle_room_is_available(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    room.is_available = True
    room.save()

    response = client.get(
        reverse(
            "admin_crm:room_toggle",
            kwargs={
                "room_id": room.id,
                "field": "is_available",
            },
        )
    )

    room.refresh_from_db()

    assert response.status_code == 200
    assert room.is_available is False


@pytest.mark.django_db
def test_toggle_room_field_invalid_field(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:room_toggle",
            kwargs={
                "room_id": room.id,
                "field": "name",
            },
        )
    )

    assert response.status_code == 400


@pytest.mark.django_db
def test_toggle_room_field_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:room_toggle",
            kwargs={
                "room_id": 999999,
                "field": "is_available",
            },
        )
    )

    assert response.status_code == 404
