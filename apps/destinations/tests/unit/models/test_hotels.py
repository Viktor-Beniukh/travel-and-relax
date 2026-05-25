import pytest

from django.db import IntegrityError

from apps.destinations.models import Hotel


@pytest.mark.django_db
class TestHotelModel:

    def test_slug_is_generated(self, destination):
        hotel = Hotel.objects.create(
            name="Radisson",
            destination=destination
        )

        assert hotel.slug == "radisson"

    def test_same_slug_can_exist_in_different_destinations(
            self,
            destination,
            another_destination
    ):
        first = Hotel.objects.create(
            name="Radisson",
            destination=destination
        )

        second = Hotel.objects.create(
            name="Radisson",
            destination=another_destination
        )

        assert first.slug == "radisson"
        assert second.slug == "radisson"

    def test_hotel_name_must_be_unique_per_destination(
        self, destination
    ):
        Hotel.objects.create(
            name="Hilton",
            destination=destination
        )

        with pytest.raises(IntegrityError):
            Hotel.objects.create(
                name="Hilton",
                destination=destination
            )

    def test_str_method(self, hotel):
        expected = (
            f"{hotel.name} "
            f"({hotel.destination.name}, "
            f"{hotel.destination.country.name})"
        )

        assert str(hotel) == expected

    @pytest.mark.parametrize(
        ("rating", "expected"),
        [
            (4.8, "Excellent"),
            (4.2, "Very Good"),
            (3.5, "Good"),
            (2.5, "Average"),
            (1.5, "Poor"),
            (None, None),
        ]
    )
    def test_rating_label(
            self,
            hotel,
            rating,
            expected
    ):
        hotel.average_rating = rating

        assert hotel.rating_label == expected
