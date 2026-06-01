import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_all_bookings_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:booking_list")
    )

    assert response.status_code == 200

    assert response.context["title"] == (
        "Travel & Relax - All Bookings"
    )
    assert "currency" in response.context

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/pages/all_bookings.html"
        in templates
    )


@pytest.mark.django_db
def test_all_bookings_block_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:booking_block")
    )

    assert response.status_code == 200

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/includes/bookings/booking_block.html"
        in templates
    )
