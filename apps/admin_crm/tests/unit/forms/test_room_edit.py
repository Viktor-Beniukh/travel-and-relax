import pytest

from apps.admin_crm.forms import RoomEditForm


@pytest.mark.django_db
def test_room_edit_form_valid(room, amenity_factory):
    amenities = [amenity_factory(name=f"Amenity {i}") for i in range(7)]

    form = RoomEditForm(data={
        "name": "Updated Room",
        "capacity": 4,
        "description": "Updated desc",
        "amenities": [a.id for a in amenities],
    }, instance=room)

    assert form.is_valid(), form.errors


@pytest.mark.django_db
def test_room_edit_form_updates_instance(room, amenity_factory):
    amenities = [amenity_factory(name=f"Amenity {i}") for i in range(7)]

    form = RoomEditForm(
        data={
            "name": "Updated Room",
            "capacity": 4,
            "description": "Updated desc",
            "amenities": [a.id for a in amenities],
        },
        instance=room,
    )

    assert form.is_valid(), form.errors

    updated_room = form.save()

    assert updated_room.name == "Updated Room"
    assert updated_room.capacity == 4


@pytest.mark.django_db
def test_room_edit_form_updates_amenities(room, amenity_factory):
    amenities = [amenity_factory(name=f"Amenity {i}") for i in range(5)]

    form = RoomEditForm(
        data={
            "name": room.name,
            "capacity": room.capacity,
            "amenities": [a.id for a in amenities],
        },
        instance=room,
    )

    assert form.is_valid(), form.errors

    room = form.save()

    assert room.amenities.count() == len(amenities)


@pytest.mark.django_db
def test_room_edit_form_without_amenities(room):
    form = RoomEditForm(
        data={
            "name": room.name,
            "capacity": room.capacity,
        },
        instance=room,
    )

    assert form.is_valid(), form.errors


@pytest.mark.django_db
def test_room_edit_form_amenities_labels(amenity_factory):
    amenities = [amenity_factory(name=f"Amenity {i}") for i in range(5)]

    form = RoomEditForm()

    labels = [
        form.fields["amenities"].label_from_instance(a)
        for a in amenities
    ]

    assert labels == [a.name for a in amenities]
