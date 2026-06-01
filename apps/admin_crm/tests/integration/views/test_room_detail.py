import pytest

from django.urls import reverse

from apps.admin_crm.forms import RoomEditForm, RoomImageForm


@pytest.mark.django_db
def test_room_detail_view_get(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:room_detail",
            kwargs={"room_id": room.id},
        )
    )

    assert response.status_code == 200

    assert response.context["room"] == room
    assert "room_form" in response.context
    assert "room_image_form" in response.context
    assert "currency" in response.context

    assert isinstance(response.context["room_form"], RoomEditForm)
    assert isinstance(response.context["room_image_form"], RoomImageForm)


@pytest.mark.django_db
def test_room_detail_view_updates_last_note_read(
    client,
    admin_user,
    room,
):
    room.notes = "Important note"
    room.last_note_read = None
    room.save()

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:room_detail",
            kwargs={"room_id": room.id},
        )
    )

    assert response.status_code == 200

    room.refresh_from_db()

    assert room.last_note_read is not None


@pytest.mark.django_db
def test_room_detail_view_without_notes_does_not_update_last_note_read(
    client,
    admin_user,
    room,
):
    room.notes = ""
    room.last_note_read = None
    room.save()

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:room_detail",
            kwargs={"room_id": room.id},
        )
    )

    assert response.status_code == 200

    room.refresh_from_db()

    assert room.last_note_read is None


@pytest.mark.django_db
def test_room_detail_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:room_detail",
            kwargs={"room_id": 999999},
        )
    )

    assert response.status_code == 404
