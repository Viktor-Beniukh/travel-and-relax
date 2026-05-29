from unittest.mock import patch

from apps.admin_crm.services.hotels_helper import (
    get_destinations,
    get_hotels_page,
    get_hotels_context,
    get_hotel_with_related
)
from apps.destinations.models import Hotel


@patch("apps.admin_crm.services.hotels_helper.cache.get")
def test_get_destinations_cache_hit(mock_cache_get):
    cached = [{"id": 1, "name": "Paris"}]
    mock_cache_get.return_value = cached

    result = get_destinations()

    assert result == cached


@patch("apps.admin_crm.services.hotels_helper.cache.get")
@patch("apps.admin_crm.services.hotels_helper.cache.set")
@patch("apps.admin_crm.services.hotels_helper.Destination.objects.select_related")
def test_get_destinations_cache_miss(
    mock_select_related,
    mock_cache_set,
    mock_cache_get,
):
    mock_cache_get.return_value = None

    qs = mock_select_related.return_value
    qs.only.return_value = [{"id": 1, "name": "Paris"}]

    result = get_destinations()

    assert result == [{"id": 1, "name": "Paris"}]

    qs.only.assert_called_once_with("id", "name", "country__name")
    mock_cache_set.assert_called_once()


@patch("apps.admin_crm.services.hotels_helper.cache.get")
def test_get_hotels_page_cache_hit(mock_cache_get, rf):
    cached = {"hotels": []}
    mock_cache_get.return_value = cached

    request = rf.get("/")

    result = get_hotels_page(request)

    assert result == cached


@patch("apps.admin_crm.services.hotels_helper.cache.get")
@patch("apps.admin_crm.services.hotels_helper.cache.set")
@patch("apps.admin_crm.services.hotels_helper.get_filtered_page")
def test_get_hotels_page_cache_miss(
    mock_filtered,
    mock_cache_set,
    mock_cache_get,
    rf,
):
    mock_cache_get.return_value = None
    mock_filtered.return_value = {"hotels": []}

    request = rf.get("/?search=hotel")

    result = get_hotels_page(request)

    assert result == {"hotels": []}

    mock_filtered.assert_called_once()
    mock_cache_set.assert_called_once()

    kwargs = mock_filtered.call_args.kwargs

    args = mock_cache_set.call_args[0]

    assert args[2] == 300

    assert kwargs["model"] == Hotel
    assert kwargs["context_object_name"] == "hotels"


@patch("apps.admin_crm.services.hotels_helper.get_hotels_page")
@patch("apps.admin_crm.services.hotels_helper.get_destinations")
def test_get_hotels_context(
    mock_destinations,
    mock_hotels,
    rf,
):
    mock_hotels.return_value = {"hotels": []}
    mock_destinations.return_value = ["Paris"]

    request = rf.get("/")

    result = get_hotels_context(request)

    assert result == {
        "hotels": [],
        "destinations": ["Paris"],
    }


@patch("apps.admin_crm.services.hotels_helper.cache.get")
def test_get_hotel_cache_hit(mock_cache_get):
    cached = {"id": 1}
    mock_cache_get.return_value = cached

    result = get_hotel_with_related(1)

    assert result == cached


@patch("apps.admin_crm.services.hotels_helper.cache.get")
@patch("apps.admin_crm.services.hotels_helper.cache.set")
@patch("apps.admin_crm.services.hotels_helper.Hotel.objects.select_related")
def test_get_hotel_cache_miss(
    mock_select_related,
    mock_cache_set,
    mock_cache_get,
):
    mock_cache_get.return_value = None

    qs = mock_select_related.return_value
    qs.prefetch_related.return_value.get.return_value = "hotel_obj"

    result = get_hotel_with_related(1)

    assert result == "hotel_obj"

    qs.prefetch_related.assert_called_once_with(
        "images",
        "amenities"
    )

    mock_cache_set.assert_called_once()

    args = mock_cache_set.call_args[0]

    assert args[2] == 600
