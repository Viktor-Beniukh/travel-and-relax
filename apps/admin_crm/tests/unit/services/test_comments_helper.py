from unittest.mock import patch

from apps.admin_crm.services.comments_helper import (
    get_comments_page,
    get_comments_context
)
from apps.blog.models import Comment


@patch("apps.admin_crm.services.comments_helper.get_filtered_page")
def test_get_comments_page(mock_filtered, rf):
    mock_filtered.return_value = {
        "comments": []
    }

    result = get_comments_page(rf.get("/"))

    assert result == {
        "comments": []
    }

    kwargs = mock_filtered.call_args.kwargs

    assert kwargs["model"] == Comment
    assert kwargs["context_object_name"] == "comments"
    assert kwargs["default_sort"] == "-created_at"

    assert kwargs["filters_config"]["user"]["field"] == "user_id"

    assert kwargs["filters_config"]["post"]["field"] == "post_id"


@patch("apps.admin_crm.services.comments_helper.get_posts")
@patch("apps.admin_crm.services.comments_helper.get_users")
@patch("apps.admin_crm.services.comments_helper.get_comments_page")
def test_get_comments_context(
    mock_page,
    mock_users,
    mock_posts,
    rf,
):
    mock_page.return_value = {
        "comments": []
    }

    mock_users.return_value = ["user1"]
    mock_posts.return_value = ["post1"]

    result = get_comments_context(
        rf.get("/")
    )

    assert result == {
        "comments": [],
        "users": ["user1"],
        "posts": ["post1"],
    }
