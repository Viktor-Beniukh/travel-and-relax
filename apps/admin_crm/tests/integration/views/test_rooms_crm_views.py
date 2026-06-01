import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_all_rooms_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:room_list")
    )

    assert response.status_code == 200

    assert response.context["title"] == (
        "Travel & Relax - Rooms"
    )
    assert "form" in response.context

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/pages/all_rooms.html"
        in templates
    )


@pytest.mark.django_db
def test_all_rooms_block_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:room_block")
    )

    assert response.status_code == 200

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/includes/rooms/room_block.html"
        in templates
    )
