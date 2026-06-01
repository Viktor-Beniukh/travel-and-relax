import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_mark_review_as_checked_view_marks_review(
    client,
    admin_user,
    review_factory,
):
    review = review_factory()

    review.is_checked = False
    review.save()

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:mark_review",
            kwargs={"review_id": review.id},
        )
    )

    review.refresh_from_db()

    assert response.status_code == 200
    assert review.is_checked is True


@pytest.mark.django_db
def test_mark_review_as_checked_view_already_checked(
    client,
    admin_user,
    review_factory,
):
    review = review_factory()

    review.is_checked = True
    review.save()

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:mark_review",
            kwargs={"review_id": review.id},
        )
    )

    review.refresh_from_db()

    assert response.status_code == 200
    assert review.is_checked is True


@pytest.mark.django_db
def test_mark_review_as_checked_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:mark_review",
            kwargs={"review_id": 999999},
        )
    )

    assert response.status_code == 404
