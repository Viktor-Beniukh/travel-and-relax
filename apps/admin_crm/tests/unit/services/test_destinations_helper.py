from unittest.mock import patch

from apps.admin_crm.services.destinations_helper import (
    get_destinations_page,
    get_cached_destination
)
from apps.destinations.models import Destination


@patch("apps.admin_crm.services.destinations_helper.cache.get")
def test_get_destinations_page_cache_hit(mock_cache_get, rf):
    cached_value = {"cached": True}
    mock_cache_get.return_value = cached_value

    request = rf.get("/")

    result = get_destinations_page(request)

    assert result == cached_value


@patch("apps.admin_crm.services.destinations_helper.cache.get")
@patch("apps.admin_crm.services.destinations_helper.cache.set")
@patch("apps.admin_crm.services.destinations_helper.get_filtered_page")
def test_get_destinations_page_cache_miss(
    mock_get_filtered_page,
    mock_cache_set,
    mock_cache_get,
    rf,
):
    mock_cache_get.return_value = None

    expected_context = {"destinations": []}
    mock_get_filtered_page.return_value = expected_context

    request = rf.get("/")

    result = get_destinations_page(request)

    assert result == expected_context

    mock_get_filtered_page.assert_called_once()
    mock_cache_set.assert_called_once()

    args = mock_cache_set.call_args[0]

    assert args[0]  # cache_key
    assert args[1] == expected_context
    assert args[2] == 300

    call_kwargs = mock_get_filtered_page.call_args.kwargs

    args = mock_cache_set.call_args[0]

    assert args[2] == 300

    assert call_kwargs["model"] == Destination
    assert call_kwargs["context_object_name"] == "destinations"
    assert call_kwargs["default_sort"] == "name"


@patch("apps.admin_crm.services.destinations_helper.cache.get")
def test_get_cached_destination_hit(mock_cache_get, rf):
    cached_obj = {"id": 1}
    mock_cache_get.return_value = cached_obj

    result = get_cached_destination(1)

    assert result == cached_obj


@patch("apps.admin_crm.services.destinations_helper.cache.get")
@patch("apps.admin_crm.services.destinations_helper.cache.set")
@patch("apps.admin_crm.services.destinations_helper.Destination.objects.select_related")
def test_get_cached_destination_miss(
    mock_select_related,
    mock_cache_set,
    mock_cache_get,
    rf,
):
    mock_cache_get.return_value = None

    qs_mock = mock_select_related.return_value
    qs_mock.get.return_value = "destination_obj"

    result = get_cached_destination(1)

    assert result == "destination_obj"

    qs_mock.get.assert_called_once_with(pk=1)
    mock_cache_set.assert_called_once()

    args = mock_cache_set.call_args[0]

    assert args[2] == 600
