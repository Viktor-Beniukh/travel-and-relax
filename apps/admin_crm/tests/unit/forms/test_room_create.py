import pytest

from decimal import Decimal

from apps.admin_crm.forms import RoomCreateForm


@pytest.mark.django_db
def test_room_create_form_valid(hotel):
    form = RoomCreateForm(data={
        "name": "Room Test",
        "capacity": 3,
        "price_per_night": Decimal("100"),
        "description": "Nice room",
        "hotel": hotel,
    })

    assert form.is_valid(), form.errors


@pytest.mark.django_db
def test_room_create_form_with_amenities(hotel, amenity_factory):
    amenities = [amenity_factory(name=f"Amenity {i}") for i in range(7)]

    form = RoomCreateForm(data={
        "name": "Room Test",
        "capacity": 3,
        "price_per_night": Decimal("100"),
        "description": "Nice room",
        "hotel": hotel,
        "amenities": [a.id for a in amenities],
    })

    assert form.is_valid(), form.errors


@pytest.mark.django_db
def test_room_create_form_without_amenities(hotel):
    form = RoomCreateForm(data={
        "name": "Room Test",
        "capacity": 3,
        "price_per_night": Decimal("100"),
        "description": "Nice room",
        "hotel": hotel,
    })

    assert form.is_valid(), form.errors


@pytest.mark.django_db
def test_room_create_form_saves_amenities(hotel, amenity_factory):
    amenities = [amenity_factory(name=f"Amenity {i}") for i in range(7)]

    form = RoomCreateForm(data={
        "name": "Room Test",
        "capacity": 3,
        "price_per_night": Decimal("100"),
        "description": "Nice room",
        "hotel": hotel,
        "amenities": [a.id for a in amenities],
    })

    assert form.is_valid(), form.errors

    room = form.save()

    assert room.amenities.count() == len(amenities)


@pytest.mark.django_db
def test_room_create_form_amenities_labels(amenity_factory):
    amenities = [amenity_factory(name=f"Amenity {i}") for i in range(7)]

    form = RoomCreateForm()

    labels = [form.fields["amenities"].label_from_instance(a) for a in amenities]

    assert labels == [a.name for a in amenities]


@pytest.mark.django_db
def test_room_create_form_invalid_hotel():
    form = RoomCreateForm(data={
        "name": "Room Test",
        "capacity": 3,
        "price_per_night": Decimal("100"),
        "description": "Nice room",
        "hotel": 9999999,
    })

    assert not form.is_valid()
    assert "hotel" in form.errors
