from unittest.mock import patch

from apps.admin_crm.services.refunds_helper import (
    get_refunds_page,
    get_refunds_context
)
from apps.payments.models import RefundGroup


@patch("apps.admin_crm.services.refunds_helper.get_filtered_page")
def test_get_refunds_page(mock_filtered, rf):
    mock_filtered.return_value = {
        "refunds": []
    }

    result = get_refunds_page(rf.get("/"))

    assert result == {
        "refunds": []
    }

    kwargs = mock_filtered.call_args.kwargs

    assert kwargs["model"] == RefundGroup
    assert kwargs["context_object_name"] == "refunds"
    assert kwargs["default_sort"] == "-created_at"

    assert kwargs["filters_config"]["user"]["field"] == "booking__user_id"
    assert kwargs["filters_config"]["status"]["field"] == "status"


@patch("apps.admin_crm.services.refunds_helper.get_users")
@patch("apps.admin_crm.services.refunds_helper.get_refunds_page")
def test_get_refunds_context(
    mock_page,
    mock_users,
    rf,
):
    mock_page.return_value = {
        "refunds": []
    }

    mock_users.return_value = ["user1"]

    result = get_refunds_context(
        rf.get("/")
    )

    assert result == {
        "refunds": [],
        "users": ["user1"],
    }
