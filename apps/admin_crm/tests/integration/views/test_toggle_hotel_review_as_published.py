import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_toggle_hotel_review_as_published_view_publish_review(
    client,
    admin_user,
    hotel_review,
):

    hotel_review.is_published = False
    hotel_review.save()

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:hotel_review_toggle",
            kwargs={
                "review_id": hotel_review.id,
                "field": "is_published",
            },
        )
    )

    hotel_review.refresh_from_db()

    assert response.status_code == 200
    assert hotel_review.is_published is True


@pytest.mark.django_db
def test_toggle_review_as_published_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:hotel_review_toggle",
            kwargs={
                "review_id": 999999,
                "field": "is_published",
            },
        )
    )

    assert response.status_code == 404
