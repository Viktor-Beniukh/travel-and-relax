import pytest

from apps.destinations.models import Amenity, Country, Destination
from apps.main.models import Review
from apps.subscribers.models import Subscriber


@pytest.fixture
def amenity_factory(db):
    def create_amenity(**kwargs):
        return Amenity.objects.create(
            name=kwargs.get("name", "Default Amenity")
        )
    return create_amenity


@pytest.fixture
def admin_user(db, django_user_model):
    return django_user_model.objects.create_user(
        username="adminuser",
        email="admin@test.com",
        password="adminpass123",
        is_staff=True,
        is_superuser=True
    )


@pytest.fixture
def subscriber_factory(user_factory):

    def create_subscriber(**kwargs):
        user = kwargs.pop("user", user_factory())

        return Subscriber.objects.create(
            user=user,
            is_subscribed=kwargs.pop("is_subscribed", True),
            **kwargs
        )

    return create_subscriber


@pytest.fixture
def subscribers(subscriber_factory):
    return [
        subscriber_factory(is_subscribed=True),
        subscriber_factory(is_subscribed=False),
        subscriber_factory(is_subscribed=True),
    ]


@pytest.fixture
def review_factory(user_factory):

    def create_review(**kwargs):
        user = kwargs.pop("user", user_factory())

        return Review.objects.create(
            user=user,
            content=kwargs.pop("content", "Test review"),
            is_checked=kwargs.pop("is_checked", False),
            is_published=kwargs.pop("is_published", False),
            **kwargs
        )

    return create_review


@pytest.fixture
def country_factory():

    counter = 0

    def create_country(**kwargs):
        nonlocal counter
        counter += 1

        return Country.objects.create(
            name=kwargs.pop("name", f"Country {counter}"),
            code=kwargs.pop("code", f"Code {counter}"),
            **kwargs
        )

    return create_country


@pytest.fixture
def destination_factory(country_factory):

    counter = 0

    def create_destination(**kwargs):
        nonlocal counter
        counter += 1

        country = kwargs.pop("country", country_factory())

        return Destination.objects.create(
            name=kwargs.pop("name", f"Destination {counter}"),
            country=country,
            is_active=kwargs.pop("is_active", True),
            is_popular=kwargs.pop("is_popular", False),
            **kwargs
        )

    return create_destination
