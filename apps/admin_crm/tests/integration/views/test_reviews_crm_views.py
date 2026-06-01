import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_all_reviews_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:review_list")
    )

    assert response.status_code == 200

    assert response.context["title"] == (
        "Travel & Relax - All Reviews"
    )

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/pages/all_reviews.html"
        in templates
    )


@pytest.mark.django_db
def test_all_reviews_view_partial(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:review_list_partial")
    )

    assert response.status_code == 200

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/includes/reviews/review_block.html"
        in templates
    )
