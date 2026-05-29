import pytest

from apps.admin_crm.services.get_pages_helper import get_filtered_page
from apps.destinations.models import Destination


@pytest.mark.django_db
def test_get_filtered_page_returns_all_objects(
    rf,
    destination_factory,
):
    destination_factory(name="Paris")
    destination_factory(name="London")

    request = rf.get("/")

    context = get_filtered_page(
        request=request,
        model=Destination,
        context_object_name="destinations",
    )

    assert len(context["destinations"]) == 2


@pytest.mark.django_db
def test_get_filtered_page_search(
    rf,
    destination_factory,
):
    paris = destination_factory(name="Paris")
    destination_factory(name="London")

    request = rf.get("/", {"search": "Par"})

    context = get_filtered_page(
        request=request,
        model=Destination,
        search_fields=("name",),
        context_object_name="destinations",
    )

    results = list(context["destinations"])

    assert results == [paris]


@pytest.mark.django_db
def test_get_filtered_page_bool_filter(
    rf,
    destination_factory,
):
    destination_factory(is_active=True)
    destination_factory(is_active=False)

    request = rf.get("/", {"is_active": "true"})

    context = get_filtered_page(
        request=request,
        model=Destination,
        filters_config={
            "is_active": {
                "field": "is_active",
                "type": "bool",
            }
        },
        context_object_name="destinations",
    )

    assert len(context["destinations"]) == 1


@pytest.mark.django_db
def test_get_filtered_page_int_filter(
    rf,
    destination_factory,
    country_factory,
):
    country1 = country_factory()
    country2 = country_factory()

    destination_factory(country=country1)
    destination_factory(country=country2)

    request = rf.get("/", {"country": str(country1.id)})

    context = get_filtered_page(
        request=request,
        model=Destination,
        filters_config={
            "country": {
                "field": "country_id",
                "type": "int",
            }
        },
        context_object_name="destinations",
    )

    assert len(context["destinations"]) == 1


@pytest.mark.django_db
def test_get_filtered_page_invalid_int_filter(
    rf,
    destination_factory,
):
    destination_factory()
    destination_factory()

    request = rf.get("/", {"country": "abc"})

    context = get_filtered_page(
        request=request,
        model=Destination,
        filters_config={
            "country": {
                "field": "country_id",
                "type": "int",
            }
        },
        context_object_name="destinations",
    )

    assert len(context["destinations"]) == 2


@pytest.mark.django_db
def test_get_filtered_page_sort_desc(
    rf,
    destination_factory,
):
    destination_factory(name="A")
    destination_factory(name="Z")

    request = rf.get("/", {"sort": "name_desc"})

    context = get_filtered_page(
        request=request,
        model=Destination,
        sort_map={
            "name_desc": "-name",
        },
        context_object_name="destinations",
    )

    names = [obj.name for obj in context["destinations"]]

    assert names == ["Z", "A"]


@pytest.mark.django_db
def test_get_filtered_page_default_sort(
    rf,
    destination_factory,
):
    destination_factory(name="Z")
    destination_factory(name="A")

    request = rf.get("/")

    context = get_filtered_page(
        request=request,
        model=Destination,
        default_sort="name",
        context_object_name="destinations",
    )

    names = [obj.name for obj in context["destinations"]]

    assert names == ["A", "Z"]


@pytest.mark.django_db
def test_get_filtered_page_context_key(
    rf,
):
    request = rf.get("/")

    context = get_filtered_page(
        request=request,
        model=Destination,
        context_object_name="destinations",
    )

    assert "destinations" in context
