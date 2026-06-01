import json
import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_room_notes_edit_view_get(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:room_note_edit",
            kwargs={"room_id": room.id},
        )
    )

    assert response.status_code == 200
    assert "form" in response.context
    assert response.context["room"] == room

    assert response.headers["HX-Trigger"] == json.dumps({
        "openRoomNoteModal": True
    })


@pytest.mark.django_db
def test_room_notes_edit_view_updates_timestamp_when_changed(
    client,
    admin_user,
    room,
):
    room.notes = "old note"
    room.save()

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_note_edit",
            kwargs={"room_id": room.id},
        ),
        {
            "notes": "new note",
        },
    )

    assert response.status_code == 200

    room.refresh_from_db()

    assert room.notes == "new note"
    assert room.last_note_update is not None


@pytest.mark.django_db
def test_room_notes_edit_view_does_not_update_timestamp_if_notes_same(
    client,
    admin_user,
    room,
):
    room.notes = "same note"
    room.save()

    old_time = room.last_note_update

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_note_edit",
            kwargs={"room_id": room.id},
        ),
        {
            "notes": "same note",
        },
    )

    assert response.status_code == 200

    room.refresh_from_db()

    assert room.last_note_update == old_time


@pytest.mark.django_db
def test_room_notes_edit_view_invalid_form(
    client,
    admin_user,
    room,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:room_note_edit",
            kwargs={"room_id": room.id},
        ),
        {"notes": ""},
    )

    assert response.status_code == 200

    assert "room" in response.context
