import pytest

from apps.admin_crm.forms import HotelEditForm


@pytest.mark.django_db
def test_hotel_edit_form_valid(hotel, amenity_factory):
    amenities = [amenity_factory(name=f"Amenity {i}") for i in range(7)]

    form = HotelEditForm(data={
        "name": "Updated Hotel",
        "address": "Kyiv",
        "stars": 4,
        "description": "Updated desc",
        "amenities": [a.id for a in amenities],
    }, instance=hotel)

    assert form.is_valid(), form.errors


@pytest.mark.django_db
def test_hotel_edit_form_updates_instance(hotel, amenity_factory):
    amenities = [amenity_factory(name=f"Amenity {i}") for i in range(7)]

    form = HotelEditForm(
        data={
            "name": "Updated Hotel",
            "address": "Kyiv",
            "stars": 5,
            "description": "Updated desc",
            "amenities": [a.id for a in amenities],
        },
        instance=hotel,
    )

    assert form.is_valid(), form.errors

    updated_hotel = form.save()

    assert updated_hotel.name == "Updated Hotel"
    assert updated_hotel.stars == 5


@pytest.mark.django_db
def test_hotel_edit_form_updates_amenities(hotel, amenity_factory):
    amenities = [amenity_factory(name=f"Amenity {i}") for i in range(5)]

    form = HotelEditForm(
        data={
            "name": hotel.name,
            "address": hotel.address,
            "stars": 3,
            "description": hotel.description,
            "amenities": [a.id for a in amenities],
        },
        instance=hotel,
    )

    assert form.is_valid(), form.errors

    hotel = form.save()

    assert hotel.amenities.count() == len(amenities)


@pytest.mark.django_db
def test_hotel_edit_form_without_amenities(hotel):
    form = HotelEditForm(
        data={
            "name": hotel.name,
            "address": hotel.address,
            "stars": 3,
            "description": hotel.description,
        },
        instance=hotel,
    )

    assert form.is_valid(), form.errors


@pytest.mark.django_db
def test_hotel_edit_form_amenities_labels(amenity_factory):
    amenities = [amenity_factory(name=f"Amenity {i}") for i in range(5)]

    form = HotelEditForm()

    labels = [
        form.fields["amenities"].label_from_instance(a)
        for a in amenities
    ]

    assert labels == [a.name for a in amenities]
