from unittest.mock import patch

from apps.admin_crm.services.rooms_helper import (
    get_hotels,
    get_rooms_page,
    get_rooms_context,
    get_room_with_related
)
from apps.destinations.models import Room


@patch("apps.admin_crm.services.rooms_helper.cache.get")
def test_get_hotels_cache_hit(mock_cache_get):
    cached = ["hotel1"]
    mock_cache_get.return_value = cached

    result = get_hotels()

    assert result == cached


@patch("apps.admin_crm.services.rooms_helper.cache.get")
@patch("apps.admin_crm.services.rooms_helper.cache.set")
@patch("apps.admin_crm.services.rooms_helper.Hotel.objects.select_related")
def test_get_hotels_cache_miss(
    mock_select_related,
    mock_cache_set,
    mock_cache_get,
):
    mock_cache_get.return_value = None

    qs = mock_select_related.return_value
    qs.only.return_value = ["hotel1"]

    result = get_hotels()

    assert result == ["hotel1"]

    qs.only.assert_called_once_with(
        "id",
        "name",
        "destination__name",
        "destination__country__name",
    )

    mock_cache_set.assert_called_once()


@patch("apps.admin_crm.services.rooms_helper.cache.get")
def test_get_rooms_page_cache_hit(mock_cache_get, rf):
    cached = {"rooms": []}
    mock_cache_get.return_value = cached

    result = get_rooms_page(rf.get("/"))

    assert result == cached


@patch("apps.admin_crm.services.rooms_helper.cache.get")
@patch("apps.admin_crm.services.rooms_helper.cache.set")
@patch("apps.admin_crm.services.rooms_helper.get_filtered_page")
def test_get_rooms_page_cache_miss(
    mock_filtered,
    mock_cache_set,
    mock_cache_get,
    rf,
):
    mock_cache_get.return_value = None
    mock_filtered.return_value = {"rooms": []}

    result = get_rooms_page(rf.get("/"))

    assert result == {"rooms": []}

    mock_filtered.assert_called_once()
    mock_cache_set.assert_called_once()

    kwargs = mock_filtered.call_args.kwargs

    args = mock_cache_set.call_args[0]

    assert args[2] == 300

    assert kwargs["model"] == Room
    assert kwargs["context_object_name"] == "rooms"
    assert kwargs["default_sort"] == "name"


@patch("apps.admin_crm.services.rooms_helper.get_rooms_page")
@patch("apps.admin_crm.services.rooms_helper.get_hotels")
def test_get_rooms_context(
    mock_hotels,
    mock_rooms,
    rf,
):
    mock_rooms.return_value = {"rooms": []}
    mock_hotels.return_value = ["hotel1"]

    result = get_rooms_context(rf.get("/"))

    assert result == {
        "rooms": [],
        "hotels": ["hotel1"],
    }


@patch("apps.admin_crm.services.rooms_helper.cache.get")
def test_get_room_with_related_cache_hit(mock_cache_get):
    room = object()
    mock_cache_get.return_value = room

    assert get_room_with_related(1) is room


@patch("apps.admin_crm.services.rooms_helper.cache.get")
@patch("apps.admin_crm.services.rooms_helper.cache.set")
@patch("apps.admin_crm.services.rooms_helper.Room.objects.select_related")
def test_get_room_with_related_cache_miss(
    mock_select_related,
    mock_cache_set,
    mock_cache_get,
):
    mock_cache_get.return_value = None

    qs = mock_select_related.return_value
    qs.prefetch_related.return_value.get.return_value = "room"

    result = get_room_with_related(1)

    assert result == "room"

    qs.prefetch_related.assert_called_once_with(
        "images",
        "amenities",
    )

    mock_cache_set.assert_called_once()

    args = mock_cache_set.call_args[0]

    assert args[2] == 600
