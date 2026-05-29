from unittest.mock import patch

from apps.admin_crm.services.payments_helper import (
    get_payments_context,
    get_payments_page
)
from apps.payments.models import Payment


@patch("apps.admin_crm.services.payments_helper.get_filtered_page")
def test_get_payments_page(mock_filtered, rf):
    mock_filtered.return_value = {
        "payments": []
    }

    result = get_payments_page(rf.get("/"))

    assert result == {
        "payments": []
    }

    kwargs = mock_filtered.call_args.kwargs

    assert kwargs["model"] == Payment
    assert kwargs["context_object_name"] == "payments"
    assert kwargs["default_sort"] == "-paid_at"

    assert kwargs["filters_config"]["user"]["field"] == "booking__user_id"

    assert kwargs["filters_config"]["status"]["field"] == "status"


@patch("apps.admin_crm.services.payments_helper.get_users")
@patch("apps.admin_crm.services.payments_helper.get_payments_page")
def test_get_payments_context(
    mock_page,
    mock_users,
    rf,
):
    mock_page.return_value = {
        "payments": []
    }

    mock_users.return_value = ["user1"]

    result = get_payments_context(
        rf.get("/")
    )

    assert result == {
        "payments": [],
        "users": ["user1"],
    }
