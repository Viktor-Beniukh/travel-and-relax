import pytest

from django.urls import reverse

from apps.destinations.models import RoomImage


@pytest.mark.django_db
def test_room_image_upload_view_get(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:room_image_upload",
            kwargs={"room_id": room.id},
        )
    )

    assert response.status_code == 200
    assert "room_image_form" in response.context
    assert response.context["room"] == room


@pytest.mark.django_db
def test_room_image_upload_view_create_image(
    client,
    admin_user,
    room,
    uploaded_image,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_image_upload",
            kwargs={"room_id": room.id},
        ),
        {
            "image": uploaded_image,
            "is_main": False,
            "order": 1,
        },
    )

    assert response.status_code == 200

    assert "room_image_form" in response.context

    room_image = RoomImage.objects.get(room=room)

    assert room_image.room == room
    assert room_image.order == 1
    assert room_image.is_main is False


@pytest.mark.django_db
def test_room_image_upload_view_replace_main_image(
    client,
    admin_user,
    room,
    uploaded_image,
    room_image
):

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_image_upload",
            kwargs={"room_id": room.id},
        ),
        {
            "image": uploaded_image,
            "is_main": False,
            "order": 2,
        },
    )

    assert response.status_code == 200

    room_image.refresh_from_db()

    assert room_image.is_main is True

    new_image = (
        RoomImage.objects
        .exclude(id=room_image.id)
        .get()
    )

    assert new_image.is_main is False


@pytest.mark.django_db
def test_room_image_upload_view_not_found_hotel(
    client,
    admin_user,
    uploaded_image,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_image_upload",
            kwargs={"room_id": 999999},
        ),
        {
            "image": uploaded_image,
            "is_main": False,
            "order": 1,
        },
    )

    assert response.status_code == 404
