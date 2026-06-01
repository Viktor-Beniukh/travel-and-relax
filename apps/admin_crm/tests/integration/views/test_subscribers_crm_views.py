import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_all_subscribers_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:subscriber_list")
    )

    assert response.status_code == 200

    assert response.context["title"] == (
        "Travel & Relax - All Subscribers"
    )

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/pages/all_subscribers.html"
        in templates
    )


@pytest.mark.django_db
def test_all_subscribers_view_partial(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:subscriber_list_partial")
    )

    assert response.status_code == 200

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/includes/subscribers/subscriber_block.html"
        in templates
    )
