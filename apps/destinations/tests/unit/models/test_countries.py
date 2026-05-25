import pytest

from apps.destinations.models import Country


@pytest.mark.django_db
class TestCountryModel:

    def test_country_code_is_uppercase(self):
        country = Country.objects.create(
            name="Ukraine",
            code="ua"
        )

        assert country.code == "UA"

    def test_slug_is_generated_automatically(self):
        country = Country.objects.create(
            name="United States",
            code="US"
        )

        assert country.slug == "united-states"

    def test_str_returns_name(self):
        country = Country.objects.create(
            name="Germany",
            code="DE"
        )

        assert str(country) == "Germany"
