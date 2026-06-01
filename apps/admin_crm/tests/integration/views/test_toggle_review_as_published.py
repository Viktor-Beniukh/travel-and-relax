import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_toggle_review_as_published_view_publish_review(
    client,
    admin_user,
    review_factory,
):
    review = review_factory()

    review.is_checked = True
    review.is_published = False
    review.save()

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:toggle_review",
            kwargs={"review_id": review.id},
        )
    )

    review.refresh_from_db()

    assert response.status_code == 200
    assert review.is_published is True


@pytest.mark.django_db
def test_toggle_review_as_published_view_unpublish_review(
    client,
    admin_user,
    review_factory,
):
    review = review_factory()

    review.is_checked = True
    review.is_published = True
    review.save()

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:toggle_review",
            kwargs={"review_id": review.id},
        )
    )

    review.refresh_from_db()

    assert response.status_code == 200
    assert review.is_published is False


@pytest.mark.django_db
def test_toggle_review_as_published_view_requires_checked_review(
    client,
    admin_user,
    review_factory,
):
    review = review_factory()

    review.is_checked = False
    review.is_published = False
    review.save()

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:toggle_review",
            kwargs={"review_id": review.id},
        )
    )

    review.refresh_from_db()

    assert response.status_code == 200
    assert review.is_published is False


@pytest.mark.django_db
def test_toggle_review_as_published_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:toggle_review",
            kwargs={"review_id": 999999},
        )
    )

    assert response.status_code == 404
