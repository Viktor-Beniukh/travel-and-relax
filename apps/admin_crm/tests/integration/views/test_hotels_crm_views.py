import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_all_hotels_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:hotel_list")
    )

    assert response.status_code == 200

    assert response.context["title"] == (
        "Travel & Relax - Hotels"
    )
    assert "form" in response.context

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/pages/all_hotels.html"
        in templates
    )


@pytest.mark.django_db
def test_all_hotels_block_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:hotel_block")
    )

    assert response.status_code == 200

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/includes/hotels/hotel_block.html"
        in templates
    )
