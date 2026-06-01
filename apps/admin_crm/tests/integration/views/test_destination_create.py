import json
import pytest

from django.urls import reverse

from apps.destinations.models import Destination


@pytest.mark.django_db
def test_destination_create_view_success(
    client,
    admin_user,
    country,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:destination_create"),
        {
            "name": "Paris",
            "country": country.id,
            "description": "Beautiful city",
        },
    )

    assert response.status_code == 200

    assert json.loads(response["HX-Trigger"]) == {
        "destinationCreated": True
    }

    assert Destination.objects.filter(
        name="Paris",
        country=country,
    ).exists()


@pytest.mark.django_db
def test_destination_create_view_invalid_form(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse("admin_crm:destination_create"),
        {
            "name": "",
        }
    )

    assert response.status_code == 400

    assert "form" in response.context
    assert response.context["form"].errors


@pytest.mark.django_db
def test_destination_create_view_saves_data(
    client,
    admin_user,
    country,
):
    client.force_login(admin_user)

    client.post(
        reverse("admin_crm:destination_create"),
        {
            "name": "Rome",
            "country": country.id,
            "description": "Italy",
        },
    )

    destination = Destination.objects.get(name="Rome")

    assert destination.country == country
    assert destination.description == "Italy"
