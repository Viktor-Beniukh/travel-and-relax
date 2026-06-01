import json
import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_destination_edit_view_get(client, admin_user, destination):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:destination_edit",
            kwargs={"destination_id": destination.id},
        )
    )

    assert response.status_code == 200

    assert response.context["destination"] == destination
    assert "form" in response.context

    assert json.loads(response["HX-Trigger"]) == {
        "openDestinationModal": True
    }


@pytest.mark.django_db
def test_destination_edit_view_post_success(
    client,
    admin_user,
    destination,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:destination_edit",
            kwargs={"destination_id": destination.id},
        ),
        {
            "name": "Bukovel1",
        },
    )

    destination.refresh_from_db()

    assert response.status_code == 200

    assert destination.name == "Bukovel1"

    assert json.loads(response["HX-Trigger"]) == {
        "destinationUpdated": {
            "destination_id": destination.id,
        }
    }


@pytest.mark.django_db
def test_destination_edit_view_invalid_form(
    client,
    admin_user,
    destination,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:destination_edit",
            kwargs={"destination_id": destination.id},
        ),
        {
            "name": "",
        },
    )

    assert response.status_code == 200

    assert "form" in response.context
    assert response.context["form"].errors

    assert json.loads(response["HX-Trigger"]) == {
        "openDestinationModal": True
    }


@pytest.mark.django_db
def test_destination_edit_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:destination_edit",
            kwargs={"destination_id": 999999},
        )
    )

    assert response.status_code == 404
