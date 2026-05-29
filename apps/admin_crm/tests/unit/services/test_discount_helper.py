from unittest.mock import patch

from apps.admin_crm.services.discount_helper import (
    get_discounts_page,
    get_discounts_context,
    get_discount_with_related
)
from apps.pricing.models import RoomDiscount


@patch("apps.admin_crm.services.discount_helper.get_filtered_page")
def test_get_discounts_page(mock_filtered, rf):
    mock_filtered.return_value = {"discounts": []}

    request = rf.get("/")

    result = get_discounts_page(request)

    assert result == {"discounts": []}

    kwargs = mock_filtered.call_args.kwargs

    assert kwargs["model"] == RoomDiscount
    assert kwargs["context_object_name"] == "discounts"
    assert kwargs["default_sort"] == "-priority"


@patch("apps.admin_crm.services.discount_helper.get_rooms")
@patch("apps.admin_crm.services.discount_helper.get_discounts_page")
def test_get_discounts_context(
    mock_page,
    mock_rooms,
    rf,
):
    mock_page.return_value = {
        "discounts": []
    }

    mock_rooms.return_value = [
        "room1",
        "room2",
    ]

    result = get_discounts_context(
        rf.get("/")
    )

    assert result == {
        "discounts": [],
        "rooms": [
            "room1",
            "room2",
        ]
    }


@patch(
    "apps.admin_crm.services.discount_helper.RoomDiscount.objects.select_related"
)
def test_get_discount_with_related(
    mock_select_related,
):
    qs = mock_select_related.return_value

    qs.get.return_value = "discount"

    result = get_discount_with_related(1)

    assert result == "discount"

    qs.get.assert_called_once_with(id=1)
