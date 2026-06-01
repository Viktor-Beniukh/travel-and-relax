import pytest

from unittest.mock import patch

from django.urls import reverse

from apps.destinations.models import RoomImage


@pytest.mark.django_db
def test_room_image_delete_view_success(
    client,
    admin_user,
    room_image,
):
    client.force_login(admin_user)

    image_id = room_image.id

    response = client.get(
        reverse(
            "admin_crm:room_image_delete",
            kwargs={"image_id": image_id},
        )
    )

    assert response.status_code == 200
    assert not RoomImage.objects.filter(id=image_id).exists()


@pytest.mark.django_db
def test_room_image_delete_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:room_image_delete",
            kwargs={"image_id": 999999},
        )
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_room_image_delete_view_returns_room_in_context(
    client,
    admin_user,
    room_image,
):
    client.force_login(admin_user)

    room = room_image.room

    response = client.get(
        reverse(
            "admin_crm:room_image_delete",
            kwargs={"image_id": room_image.id},
        )
    )

    assert response.status_code == 200
    assert response.context["room"].id == room.id


@pytest.mark.django_db
def test_room_image_delete_removes_file(
    client,
    admin_user,
    room_image,
):
    client.force_login(admin_user)

    image_path = room_image.image.path

    with patch(
        "apps.admin_crm.views.os.path.isfile",
        return_value=True,
    ):
        with patch(
            "apps.admin_crm.views.os.remove"
        ) as mock_remove:

            response = client.get(
                reverse(
                    "admin_crm:room_image_delete",
                    kwargs={"image_id": room_image.id},
                )
            )

    assert response.status_code == 200
    mock_remove.assert_called_once_with(image_path)
