import pytest

from apps.admin_crm.services.reviews_context import get_reviews_context


@pytest.mark.django_db
def test_get_reviews_context_without_filters(rf, review_factory):

    review_factory()
    review_factory()

    request = rf.get("/")

    context = get_reviews_context(request)

    assert len(context["reviews"]) == 2
    assert context["selected_user_id"] is None


@pytest.mark.django_db
def test_get_reviews_context_filter_by_user(
    rf,
    user_factory,
    review_factory,
):
    user1 = user_factory()
    user2 = user_factory()

    review_factory(user=user1)
    review_factory(user=user2)

    request = rf.get("/", {"user_id": user1.id})

    context = get_reviews_context(request)

    assert len(context["reviews"]) == 1
    assert context["reviews"][0].user == user1


@pytest.mark.django_db
def test_get_reviews_context_invalid_user_id(
    rf,
    review_factory,
):
    review_factory()
    review_factory()

    request = rf.get("/", {"user_id": "abc"})

    context = get_reviews_context(request)

    assert context["selected_user_id"] is None
    assert len(context["reviews"]) == 2


@pytest.mark.django_db
def test_get_reviews_context_checked_filter(
    rf,
    review_factory,
):
    review_factory(is_checked=True)
    review_factory(is_checked=False)

    request = rf.get("/", {"checked": "true"})

    context = get_reviews_context(request)

    assert len(context["reviews"]) == 1
    assert context["reviews"][0].is_checked is True


@pytest.mark.django_db
def test_get_reviews_context_published_filter(
    rf,
    review_factory,
):
    review_factory(is_published=True)
    review_factory(is_published=False)

    request = rf.get("/", {"published": "true"})

    context = get_reviews_context(request)

    assert len(context["reviews"]) == 1


@pytest.mark.django_db
def test_get_reviews_context_sort_checked_desc(
    rf,
    review_factory,
):
    review_factory(is_checked=False)
    review_factory(is_checked=True)

    request = rf.get("/", {"sort": "is_checked_desc"})

    context = get_reviews_context(request)

    reviews = list(context["reviews"])

    assert reviews[0].is_checked is True


@pytest.mark.django_db
def test_get_reviews_context_default_sort(
    rf,
    review_factory,
):
    review_factory(is_checked=False)
    review_factory(is_checked=True)

    request = rf.get("/")

    context = get_reviews_context(request)

    reviews = list(context["reviews"])

    assert reviews[0].is_checked is True


@pytest.mark.django_db
def test_get_reviews_context_users_with_reviews(
    rf,
    user_factory,
    review_factory,
):
    user1 = user_factory()
    user2 = user_factory()
    user3 = user_factory()

    review_factory(user=user1)
    review_factory(user=user2)

    request = rf.get("/")

    context = get_reviews_context(request)

    users = list(context["users_with_reviews"])

    assert user1 in users
    assert user2 in users
    assert user3 not in users


@pytest.mark.django_db
def test_get_reviews_context_first_page(
    rf,
    review_factory,
):
    for _ in range(5):
        review_factory()

    request = rf.get("/", {"page": 1})

    context = get_reviews_context(request)

    assert len(context["reviews"]) == 3


@pytest.mark.django_db
def test_get_reviews_context_second_page(
    rf,
    review_factory,
):
    for _ in range(5):
        review_factory()

    request = rf.get("/", {"page": 2})

    context = get_reviews_context(request)

    assert len(context["reviews"]) == 2
    assert context["start_index"] == 4
