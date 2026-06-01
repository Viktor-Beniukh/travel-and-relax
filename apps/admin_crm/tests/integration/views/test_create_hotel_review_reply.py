import pytest

from django.urls import reverse

from apps.reviews.models import HotelReview


@pytest.mark.django_db
def test_create_review_reply_view_success(
    client,
    admin_user,
    hotel_review,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:create_review_reply",
            kwargs={"review_id": hotel_review.id},
        ),
        {
            "comment": "Thank you for your feedback",
        },
    )

    reply = HotelReview.objects.get(parent=hotel_review)

    assert response.status_code == 200
    assert reply.user == admin_user
    assert reply.parent == hotel_review
    assert reply.hotel == hotel_review.hotel
    assert reply.comment == "Thank you for your feedback"
    assert reply.is_published is True


@pytest.mark.django_db
def test_create_review_reply_view_own_review(
    client,
    admin_user,
    hotel_review,
):
    hotel_review.user = admin_user
    hotel_review.save()

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:create_review_reply",
            kwargs={"review_id": hotel_review.id},
        ),
        {
            "comment": "Reply",
        },
    )

    assert response.status_code == 200
    assert "Cannot reply to your own review" in response.context["error"]

    assert not HotelReview.objects.filter(parent=hotel_review).exists()


@pytest.mark.django_db
def test_create_review_reply_view_empty_comment(
    client,
    admin_user,
    hotel_review,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:create_review_reply",
            kwargs={"review_id": hotel_review.id},
        ),
        {
            "comment": "",
        },
    )

    assert response.status_code == 200
    assert response.context["error"] == "Comment is required"

    assert not HotelReview.objects.filter(parent=hotel_review).exists()


@pytest.mark.django_db
def test_create_review_reply_view_whitespace_comment(
    client,
    admin_user,
    hotel_review,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:create_review_reply",
            kwargs={"review_id": hotel_review.id},
        ),
        {
            "comment": "     ",
        },
    )

    assert response.status_code == 200
    assert response.context["error"] == "Comment is required"

    assert not HotelReview.objects.filter(parent=hotel_review).exists()


@pytest.mark.django_db
def test_create_review_reply_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:create_review_reply",
            kwargs={"review_id": 999999},
        ),
        {
            "comment": "Reply",
        },
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_create_review_reply_view_reply_to_reply_not_found(
    client,
    admin_user,
    hotel_review,
):
    reply = HotelReview.objects.create(
        user=admin_user,
        hotel=hotel_review.hotel,
        parent=hotel_review,
        comment="First reply",
        is_published=True,
    )

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:create_review_reply",
            kwargs={"review_id": reply.id},
        ),
        {
            "comment": "Second reply",
        },
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_create_review_reply_view_get_not_allowed(
    client,
    admin_user,
    hotel_review,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:create_review_reply",
            kwargs={"review_id": hotel_review.id},
        )
    )

    assert response.status_code == 405
