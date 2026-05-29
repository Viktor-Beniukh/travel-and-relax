from unittest.mock import patch

from apps.admin_crm.services.seasonal_price_helper import (
    get_seasonal_prices_page,
    get_seasonal_prices_context,
    get_seasonal_prices_with_related
)
from apps.pricing.models import SeasonalPrice


@patch("apps.admin_crm.services.seasonal_price_helper.get_filtered_page")
def test_get_seasonal_prices_page(mock_filtered, rf):
    mock_filtered.return_value = {"seasonal_prices": []}

    request = rf.get("/")

    result = get_seasonal_prices_page(request)

    assert result == {"seasonal_prices": []}

    kwargs = mock_filtered.call_args.kwargs

    assert kwargs["model"] == SeasonalPrice
    assert kwargs["context_object_name"] == "seasonal_prices"
    assert kwargs["default_sort"] == "name"


@patch("apps.admin_crm.services.seasonal_price_helper.get_rooms")
@patch("apps.admin_crm.services.seasonal_price_helper.get_seasonal_prices_page")
def test_get_seasonal_prices_context(
    mock_page,
    mock_rooms,
    rf,
):
    mock_page.return_value = {
        "seasonal_prices": []
    }

    mock_rooms.return_value = [
        "room1",
        "room2",
    ]

    result = get_seasonal_prices_context(
        rf.get("/")
    )

    assert result == {
        "seasonal_prices": [],
        "rooms": [
            "room1",
            "room2",
        ]
    }


@patch(
    "apps.admin_crm.services.seasonal_price_helper.SeasonalPrice.objects.select_related"
)
def test_get_seasonal_prices_with_related(
    mock_select_related,
):
    qs = mock_select_related.return_value

    qs.get.return_value = "seasonal_price"

    result = get_seasonal_prices_with_related(1)

    assert result == "seasonal_price"

    qs.get.assert_called_once_with(id=1)
