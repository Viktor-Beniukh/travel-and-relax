from unittest.mock import patch

from apps.admin_crm.services.posts_helper import (
    get_posts_page,
    get_posts_context
)
from apps.blog.models import Post


@patch("apps.admin_crm.services.posts_helper.get_filtered_page")
def test_get_posts_page(mock_filtered, rf):
    mock_filtered.return_value = {
        "posts": []
    }

    result = get_posts_page(rf.get("/"))

    assert result == {
        "posts": []
    }

    kwargs = mock_filtered.call_args.kwargs

    assert kwargs["model"] == Post
    assert kwargs["context_object_name"] == "posts"
    assert kwargs["default_sort"] == "-published_at"

    assert kwargs["filters_config"]["user"]["field"] == "user_id"


@patch("apps.admin_crm.services.posts_helper.get_users")
@patch("apps.admin_crm.services.posts_helper.get_posts_page")
def test_get_posts_context(
    mock_page,
    mock_users,
    rf,
):
    mock_page.return_value = {
        "posts": []
    }

    mock_users.return_value = ["user1"]

    result = get_posts_context(
        rf.get("/")
    )

    assert result == {
        "posts": [],
        "users": ["user1"],
    }
