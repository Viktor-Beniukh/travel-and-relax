import json
import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_amenity_edit_view_get(client, admin_user, amenity_factory):
    amenity = amenity_factory()

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:amenity_edit",
            kwargs={"amenity_id": amenity.id},
        )
    )

    assert response.status_code == 200

    assert response.context["amenity"] == amenity
    assert "form" in response.context

    assert json.loads(response["HX-Trigger"]) == {
        "openAmenityModal": True
    }


@pytest.mark.django_db
def test_amenity_edit_view_passes_search_query(
    client,
    admin_user,
    amenity_factory,
):
    amenity = amenity_factory()

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:amenity_edit",
            kwargs={"amenity_id": amenity.id},
        ),
        {"search": "Amen"},
    )

    assert response.context["amenity_query"] == "Amen"


@pytest.mark.django_db
def test_amenity_edit_view_post_success(
    client,
    admin_user,
    amenity_factory,
):
    amenity = amenity_factory()

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:amenity_edit",
            kwargs={"amenity_id": amenity.id},
        ),
        {
            "name": "New Amenity",
            "icon": "NEW",
        },
    )

    amenity.refresh_from_db()

    assert response.status_code == 200

    assert amenity.name == "New Amenity"
    assert amenity.icon == "NEW"

    assert json.loads(response["HX-Trigger"]) == {
        "amenityUpdated": {
            "amenity_id": amenity.id,
            "icon": amenity.icon,
        }
    }


@pytest.mark.django_db
def test_amenity_edit_view_invalid_form(
    client,
    admin_user,
    amenity_factory,
):
    amenity = amenity_factory()

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:amenity_edit",
            kwargs={"amenity_id": amenity.id},
        ),
        {
            "name": "",
            "icon": "",
        },
    )

    assert response.status_code == 200

    assert "form" in response.context
    assert response.context["form"].errors

    assert json.loads(response["HX-Trigger"]) == {
        "openAmenityModal": True
    }


@pytest.mark.django_db
def test_amenity_edit_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:amenity_edit",
            kwargs={"amenity_id": 999999},
        )
    )

    assert response.status_code == 404
