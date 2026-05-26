import json
import pytest

from apps.subscribers.models import Subscriber
from apps.subscribers.views import subscribe_view


@pytest.mark.django_db
class TestSubscriberModel:

    def test_str_returns_subscriber_email(self, user):
        subscriber = Subscriber.objects.create(
            user=user,
            email=user.email
        )

        assert str(subscriber) == user.email


@pytest.mark.django_db
def test_subscribe_view_get_returns_form(
    rf,
    user,
):
    request = rf.get("/subscribe/")
    request.user = user

    response = subscribe_view(request)

    assert response.status_code == 200


@pytest.mark.django_db
def test_subscribe_view_creates_subscriber(
    rf,
    user,
):
    assert not Subscriber.objects.filter(
        user=user
    ).exists()

    request = rf.get("/subscribe/")
    request.user = user

    subscribe_view(request)

    assert Subscriber.objects.filter(
        user=user
    ).exists()


@pytest.mark.django_db
def test_user_can_subscribe(
    rf,
    user,
):
    request = rf.post(
        "/subscribe/",
        {
            "email": "test@example.com"
        }
    )

    request.user = user

    response = subscribe_view(request)

    subscriber = user.subscriber

    assert response.status_code == 200

    assert subscriber.is_subscribed is True
    assert subscriber.email == "test@example.com"


@pytest.mark.django_db
def test_user_can_unsubscribe(
    rf,
    user,
):
    Subscriber.objects.create(
        user=user,
        email="test@example.com",
        is_subscribed=True
    )

    request = rf.post("/subscribe/")
    request.user = user

    response = subscribe_view(request)

    subscriber = Subscriber.objects.get(user=user)
    subscriber.refresh_from_db()

    assert response.status_code == 200

    assert subscriber.is_subscribed is False


@pytest.mark.django_db
def test_email_updates_only_when_subscribing(
    rf,
    user,
):
    request = rf.post(
        "/subscribe/",
        {
            "email": "new@example.com"
        }
    )

    request.user = user

    subscribe_view(request)

    subscriber = user.subscriber

    assert subscriber.email == "new@example.com"


@pytest.mark.django_db
def test_subscribe_view_returns_hx_trigger(
    rf,
    user,
):
    request = rf.post(
        "/subscribe/",
        {
            "email": "test@example.com"
        }
    )

    request.user = user

    response = subscribe_view(request)

    trigger = json.loads(
        response["HX-Trigger"]
    )

    assert (
        trigger["subscriptionChanged"]["status"]
        == "subscribed"
    )
