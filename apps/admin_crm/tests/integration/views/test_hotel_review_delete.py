import pytest

from django.urls import reverse

from apps.reviews.models import HotelReview


@pytest.mark.django_db
def test_hotel_review_delete_view_success(
    client,
    admin_user,
    hotel_review,
):
    reply = HotelReview.objects.create(
        user=admin_user,
        hotel=hotel_review.hotel,
        parent=hotel_review,
        comment="Reply",
        is_published=True,
    )

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:hotel_review_delete",
            kwargs={"review_id": reply.id},
        )
    )

    assert response.status_code == 200
    assert not HotelReview.objects.filter(id=reply.id).exists()


@pytest.mark.django_db
def test_hotel_review_delete_view_returns_reviews_context(
    client,
    admin_user,
    hotel_review,
):
    reply = HotelReview.objects.create(
        user=admin_user,
        hotel=hotel_review.hotel,
        parent=hotel_review,
        comment="Reply",
        is_published=True,
    )

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:hotel_review_delete",
            kwargs={"review_id": reply.id},
        )
    )

    assert response.status_code == 200
    assert "reviews" in response.context


@pytest.mark.django_db
def test_hotel_review_delete_view_root_review_not_found(
    client,
    admin_user,
    hotel_review,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:hotel_review_delete",
            kwargs={"review_id": hotel_review.id},
        )
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_hotel_review_delete_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:hotel_review_delete",
            kwargs={"review_id": 999999},
        )
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_hotel_review_delete_view_get_not_allowed(
    client,
    admin_user,
    hotel_review,
):
    reply = HotelReview.objects.create(
        user=admin_user,
        hotel=hotel_review.hotel,
        parent=hotel_review,
        comment="Reply",
        is_published=True,
    )

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:hotel_review_delete",
            kwargs={"review_id": reply.id},
        )
    )

    assert response.status_code == 405
