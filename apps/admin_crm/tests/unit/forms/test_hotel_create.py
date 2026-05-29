import pytest

from apps.admin_crm.forms import HotelCreateForm


@pytest.mark.django_db
def test_hotel_create_form_valid(destination):
    form = HotelCreateForm(data={
        "name": "Hotel Test",
        "address": "Kyiv",
        "destination": destination.id,
        "description": "Nice hotel",
    })

    assert form.is_valid(), form.errors


@pytest.mark.django_db
def test_hotel_create_form_with_amenities(destination, amenity_factory):
    amenities = [amenity_factory(name=f"Amenity {i}") for i in range(7)]

    form = HotelCreateForm(data={
        "name": "Hotel Test",
        "address": "Kyiv",
        "destination": destination.id,
        "description": "Nice hotel",
        "amenities": [a.id for a in amenities],
    })

    assert form.is_valid(), form.errors


@pytest.mark.django_db
def test_hotel_create_form_without_amenities(destination):
    form = HotelCreateForm(data={
        "name": "Hotel Test",
        "address": "Kyiv",
        "destination": destination.id,
        "description": "Nice hotel",
    })

    assert form.is_valid(), form.errors


@pytest.mark.django_db
def test_hotel_create_form_saves_amenities(destination, amenity_factory):
    amenities = [amenity_factory(name=f"Amenity {i}") for i in range(7)]

    form = HotelCreateForm(data={
        "name": "Hotel Test",
        "address": "Kyiv",
        "destination": destination.id,
        "description": "Nice hotel",
        "amenities": [a.id for a in amenities],
    })

    assert form.is_valid(), form.errors

    hotel = form.save()

    assert hotel.amenities.count() == len(amenities)


@pytest.mark.django_db
def test_hotel_create_form_amenities_labels(amenity_factory):
    amenities = [amenity_factory(name=f"Amenity {i}") for i in range(7)]

    form = HotelCreateForm()

    labels = [form.fields["amenities"].label_from_instance(a) for a in amenities]

    assert labels == [a.name for a in amenities]


@pytest.mark.django_db
def test_hotel_create_form_invalid_destination():
    form = HotelCreateForm(data={
        "name": "Hotel Test",
        "address": "Kyiv",
        "destination": 999999,
        "description": "Nice hotel",
    })

    assert not form.is_valid()
    assert "destination" in form.errors
