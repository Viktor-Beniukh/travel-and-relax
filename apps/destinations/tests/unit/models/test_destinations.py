import pytest

from django.db import IntegrityError

from apps.destinations.models import Destination


@pytest.mark.django_db
class TestDestinationModel:

    def test_slug_is_generated_automatically(self, country):
        destination = Destination.objects.create(
            name="Bukovel",
            country=country
        )

        assert destination.slug == "bukovel"

    def test_str_returns_name(self, country):
        destination = Destination.objects.create(
            name="Bukovel",
            country=country
        )

        assert str(destination) == f"Bukovel, {country.name}"

    def test_destination_name_must_be_unique_per_country(
        self, country
    ):
        Destination.objects.create(
            name="Bukovel",
            country=country
        )

        with pytest.raises(IntegrityError):
            Destination.objects.create(
                name="Bukovel",
                country=country
            )
