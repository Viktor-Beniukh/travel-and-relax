import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_destination_detail_view(client, admin_user, destination):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:destination_detail",
            kwargs={"destination_id": destination.id}
        )
    )

    assert response.status_code == 200

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/partials/destinations/destination_detail_modal.html"
        in templates
    )
