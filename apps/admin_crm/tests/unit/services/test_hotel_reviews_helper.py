from unittest.mock import patch

from apps.admin_crm.services.hotel_reviews_helper import (
    get_hotel_reviews_page,
    get_hotel_reviews_context
)
from apps.reviews.models import HotelReview


@patch("apps.admin_crm.services.hotel_reviews_helper.get_filtered_page")
def test_get_hotel_reviews_page(mock_filtered, rf):
    mock_filtered.return_value = {
        "reviews": []
    }

    result = get_hotel_reviews_page(rf.get("/"))

    assert result == {
        "reviews": []
    }

    kwargs = mock_filtered.call_args.kwargs

    assert kwargs["model"] == HotelReview
    assert kwargs["context_object_name"] == "reviews"
    assert kwargs["default_sort"] == "-created_at"

    assert kwargs["filters_config"]["user"]["field"] == "user_id"
    assert kwargs["filters_config"]["hotel"]["field"] == "hotel_id"


@patch("apps.admin_crm.services.hotel_reviews_helper.get_hotels")
@patch("apps.admin_crm.services.hotel_reviews_helper.get_users")
@patch("apps.admin_crm.services.hotel_reviews_helper.get_hotel_reviews_page")
def test_get_hotel_reviews_context(
    mock_page,
    mock_users,
    mock_hotels,
    rf,
):
    mock_page.return_value = {
        "reviews": []
    }

    mock_users.return_value = ["user1"]
    mock_hotels.return_value = ["hotel1"]

    result = get_hotel_reviews_context(
        rf.get("/")
    )

    assert result == {
        "reviews": [],
        "users": ["user1"],
        "hotels": ["hotel1"],
    }
