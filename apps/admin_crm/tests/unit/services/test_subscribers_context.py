import pytest

from apps.admin_crm.services.subscribers_context import get_subscribers_context


@pytest.mark.django_db
def test_get_subscribers_context_without_filter(rf, subscribers):
    request = rf.get("/")

    context = get_subscribers_context(request)

    assert "page_obj" in context
    assert "subscribers" in context
    assert context["subscribed_filter"] is None


@pytest.mark.django_db
def test_get_subscribers_context_filter_true(rf, subscriber_factory):
    subscriber_factory(is_subscribed=True)
    subscriber_factory(is_subscribed=False)

    request = rf.get("/", {"subscribed": "true"})

    context = get_subscribers_context(request)

    assert len(context["subscribers"]) == 1
    assert context["subscribers"][0].is_subscribed is True


@pytest.mark.django_db
def test_get_subscribers_context_filter_false(rf, subscriber_factory):
    subscriber_factory(is_subscribed=True)
    subscriber_factory(is_subscribed=False)

    request = rf.get("/", {"subscribed": "false"})

    context = get_subscribers_context(request)

    assert len(context["subscribers"]) == 1
    assert context["subscribers"][0].is_subscribed is False


@pytest.mark.django_db
def test_get_subscribers_context_invalid_filter(rf, subscriber_factory):
    subscriber_factory(is_subscribed=True)
    subscriber_factory(is_subscribed=False)

    request = rf.get("/", {"subscribed": "invalid"})

    context = get_subscribers_context(request)

    assert len(context["subscribers"]) == 2


@pytest.mark.django_db
def test_get_subscribers_context_pagination(rf, subscriber_factory):
    for _ in range(15):
        subscriber_factory()

    request = rf.get("/", {"page": 1})

    context = get_subscribers_context(request)

    assert len(context["subscribers"]) == 10


@pytest.mark.django_db
def test_get_subscribers_context_second_page(rf, subscriber_factory):
    for _ in range(15):
        subscriber_factory()

    request = rf.get("/", {"page": 2})

    context = get_subscribers_context(request)

    assert len(context["subscribers"]) == 5


@pytest.mark.django_db
def test_get_subscribers_context_start_index(rf, subscriber_factory):
    for _ in range(15):
        subscriber_factory()

    request = rf.get("/", {"page": 2})

    context = get_subscribers_context(request)

    assert context["start_index"] == 11
