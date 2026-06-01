import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_all_hotel_reviews_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:hotel_review_list")
    )

    assert response.status_code == 200

    assert response.context["title"] == (
        "Travel & Relax - Hotel Reviews"
    )

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/pages/hotel_review_list.html"
        in templates
    )


@pytest.mark.django_db
def test_all_hotel_reviews_block_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:hotel_review_block")
    )

    assert response.status_code == 200

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/includes/hotel_reviews/hotel_review_block.html"
        in templates
    )


@pytest.mark.django_db
def test_all_hotel_reviews_table_body(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:hotel_reviews_table_body")
    )

    assert response.status_code == 200

    assert "reviews" in response.context

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/includes/hotel_reviews/hotel_reviews_table_body.html"
        in templates
    )


@pytest.mark.django_db
def test_hotel_review_detail_success(client, admin_user, hotel_review):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:hotel_review_detail",
            kwargs={"review_id": hotel_review.id}
        )
    )

    assert response.status_code == 200

    assert "review" in response.context

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/partials/hotel_reviews/hotel_review_detail.html"
        in templates
    )


@pytest.mark.django_db
def test_hotel_review_detail_not_found(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:hotel_review_detail",
            kwargs={"review_id": 999999}
        )
    )

    assert response.status_code == 404
