import pytest

from apps.destinations.models import Amenity


@pytest.mark.django_db
class TestAmenityModel:

    def test_slug_is_generated_automatically(self):
        amenity = Amenity.objects.create(
            name="Wi-Fi",
        )

        assert amenity.slug == "wi-fi"

    def test_str_returns_name(self):
        amenity = Amenity.objects.create(
            name="Wi-Fi",
        )

        assert str(amenity) == "Wi-Fi"
