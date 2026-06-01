import pytest

from django.urls import reverse

from apps.destinations.models import Country, Amenity


@pytest.mark.django_db
def test_crm_dictionary_view_get(
    client,
    admin_user,
    country_factory,
    amenity_factory,
):
    country = country_factory()
    amenity = amenity_factory()

    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:crm_dictionary")
    )

    assert response.status_code == 200

    assert response.context["title"] == (
        "Travel & Relax - Countries & Amenities"
    )

    assert country in response.context["countries"]
    assert amenity in response.context["amenities"]

    assert "country_form" in response.context
    assert "amenity_form" in response.context


@pytest.mark.django_db
def test_crm_dictionary_view_country_search(
    client,
    admin_user,
):
    ukraine = Country.objects.create(
        name="Ukraine",
        code="UA",
    )

    Country.objects.create(
        name="Germany",
        code="DE",
    )

    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:crm_dictionary"),
        {"country_search": "Ukr"},
    )

    countries = response.context["countries"]

    assert list(countries) == [ukraine]


@pytest.mark.django_db
def test_crm_dictionary_view_country_search_by_code(
    client,
    admin_user,
):
    ukraine = Country.objects.create(
        name="Ukraine",
        code="UA",
    )

    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:crm_dictionary"),
        {"country_search": "UA"},
    )

    assert list(response.context["countries"]) == [ukraine]


@pytest.mark.django_db
def test_crm_dictionary_view_amenity_search(
    client,
    admin_user,
):
    wifi = Amenity.objects.create(
        name="WiFi",
        icon="wifi",
    )

    Amenity.objects.create(
        name="Pool",
        icon="pool",
    )

    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:crm_dictionary"),
        {"amenity_search": "wifi"},
    )

    amenities = response.context["amenities"]

    assert list(amenities) == [wifi]


@pytest.mark.django_db
def test_crm_dictionary_view_htmx_country_search(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:crm_dictionary"),
        {"country_search": "UA"},
        HTTP_HX_REQUEST="true",
    )

    assert response.status_code == 200

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/partials/country/countries_table.html"
        in templates
    )


@pytest.mark.django_db
def test_crm_dictionary_view_htmx_amenity_search(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:crm_dictionary"),
        {"amenity_search": "wifi"},
        HTTP_HX_REQUEST="true",
    )

    assert response.status_code == 200

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/partials/amenities/amenities_table.html"
        in templates
    )
