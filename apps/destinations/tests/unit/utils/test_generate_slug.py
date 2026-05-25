import pytest

from apps.destinations.services.generate_slug import generate_unique_slug
from apps.destinations.models import Country


@pytest.mark.django_db
def test_generate_unique_slug():
    Country.objects.create(
        name="France",
        slug="france",
        code="FR"
    )

    slug = generate_unique_slug(
        model=Country,
        value="France"
    )

    assert slug == "france-1"
