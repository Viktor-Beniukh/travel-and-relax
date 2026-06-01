import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_room_notes_delete_view_clears_notes(
    client,
    admin_user,
    room,
):
    room.notes = "Some note"
    room.save()

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_note_delete",
            kwargs={"room_id": room.id},
        )
    )

    assert response.status_code == 200

    room.refresh_from_db()

    assert room.notes == ""
    assert room.last_note_update is not None
    assert room.last_note_read is not None


@pytest.mark.django_db
def test_room_notes_delete_view_no_notes(
    client,
    admin_user,
    room,
):
    room.notes = ""
    room.last_note_update = None
    room.last_note_read = None
    room.save()

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_note_delete",
            kwargs={"room_id": room.id},
        )
    )

    assert response.status_code == 200

    room.refresh_from_db()

    assert room.notes == ""
    assert room.last_note_update is None


@pytest.mark.django_db
def test_room_notes_delete_view_returns_room(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_note_delete",
            kwargs={"room_id": room.id},
        )
    )

    assert response.status_code == 200
    assert response.context["room"].id == room.id


@pytest.mark.django_db
def test_room_notes_delete_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_note_delete",
            kwargs={"room_id": 999999},
        )
    )

    assert response.status_code == 404
