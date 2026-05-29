from unittest.mock import patch

from apps.admin_crm.services.bookings_helper import (
    get_bookings_page,
    get_bookings_context
)
from apps.booking.models import Booking


@patch("apps.admin_crm.services.bookings_helper.get_filtered_page")
def test_get_bookings_page(mock_filtered, rf):
    mock_filtered.return_value = {
        "bookings": []
    }

    result = get_bookings_page(rf.get("/"))

    assert result == {
        "bookings": []
    }

    kwargs = mock_filtered.call_args.kwargs

    assert kwargs["model"] == Booking
    assert kwargs["context_object_name"] == "bookings"
    assert kwargs["default_sort"] == "check_in"

    assert kwargs["filters_config"]["user"]["field"] == "user_id"

    assert kwargs["filters_config"]["room"]["field"] == "room_id"

    assert kwargs["filters_config"]["status"]["field"] == "status"


@patch("apps.admin_crm.services.bookings_helper.get_rooms")
@patch("apps.admin_crm.services.bookings_helper.get_users")
@patch("apps.admin_crm.services.bookings_helper.get_bookings_page")
def test_get_bookings_context(
    mock_page,
    mock_users,
    mock_rooms,
    rf,
):
    mock_page.return_value = {
        "bookings": []
    }

    mock_users.return_value = ["user1"]
    mock_rooms.return_value = ["room1"]

    result = get_bookings_context(
        rf.get("/")
    )

    assert result == {
        "bookings": [],
        "users": ["user1"],
        "rooms": ["room1"],
    }
