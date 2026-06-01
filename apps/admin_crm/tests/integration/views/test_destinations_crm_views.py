import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_all_destinations_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:destination_list")
    )

    assert response.status_code == 200

    assert response.context["title"] == (
        "Travel & Relax - Destinations"
    )
    assert "form" in response.context

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/pages/all_destinations.html"
        in templates
    )


@pytest.mark.django_db
def test_all_destinations_block_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:destination_block")
    )

    assert response.status_code == 200

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/includes/destinations/destination_block.html"
        in templates
    )
