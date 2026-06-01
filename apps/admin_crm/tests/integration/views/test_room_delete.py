import pytest

from django.urls import reverse

from apps.destinations.models import Room


@pytest.mark.django_db
def test_room_delete_view_success(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    room_id = room.id

    response = client.post(
        reverse(
            "admin_crm:room_delete",
            kwargs={"room_id": room_id},
        )
    )

    assert response.status_code == 200
    assert not Room.objects.filter(id=room_id).exists()


@pytest.mark.django_db
def test_room_delete_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_delete",
            kwargs={"room_id": 999999},
        )
    )

    assert response.status_code == 404
