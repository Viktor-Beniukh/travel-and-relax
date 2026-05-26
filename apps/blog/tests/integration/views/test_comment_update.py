import json
import pytest

from django.http import Http404

from apps.blog.views import comment_update_view


@pytest.mark.django_db
def test_comment_update_get_returns_form(
    rf,
    post_comment_factory,
    other_user,
    post
):
    comment = post_comment_factory(other_user=other_user, post=post)

    request = rf.get(
        f"/comments/{comment.id}/edit/"
    )

    request.user = other_user

    response = comment_update_view(
        request,
        comment.id
    )

    assert response.status_code == 200

    assert "HX-Trigger" in response


@pytest.mark.django_db
def test_comment_update_updates_comment(
    rf,
    post_comment_factory,
    other_user,
    post
):
    comment = post_comment_factory(other_user=other_user, post=post)

    request = rf.post(
        f"/comments/{comment.id}/edit/",
        {
            "content": "Updated comment"
        }
    )

    request.user = other_user

    response = comment_update_view(
        request,
        comment.id
    )

    comment.refresh_from_db()

    assert response.status_code == 200
    assert comment.content == "Updated comment"


@pytest.mark.django_db
def test_comment_update_returns_hx_trigger(
    rf,
    post_comment_factory,
    other_user,
    post
):
    comment = post_comment_factory(other_user=other_user, post=post)

    request = rf.post(
        f"/comments/{comment.id}/edit/",
        {
            "content": "Updated comment"
        }
    )

    request.user = other_user

    response = comment_update_view(
        request,
        comment.id
    )

    trigger = json.loads(
        response["HX-Trigger"]
    )

    assert trigger["commentUpdated"]["comment_id"] == comment.id


@pytest.mark.django_db
def test_comment_update_invalid_form_returns_form(
    rf,
    post_comment_factory,
    other_user,
    post
):
    comment = post_comment_factory(other_user=other_user, post=post)

    request = rf.post(
        f"/comments/{comment.id}/edit/",
        {
            "content": ""
        }
    )

    request.user = other_user

    response = comment_update_view(
        request,
        comment.id
    )

    assert response.status_code == 200

    assert "HX-Trigger" in response


@pytest.mark.django_db
def test_comment_update_forbidden_for_another_user(
    rf,
    post_comment_factory,
    other_user,
    another_user,
    post
):
    comment = post_comment_factory(other_user=other_user, post=post)

    request = rf.get(
        f"/comments/{comment.id}/edit/"
    )

    request.user = another_user

    with pytest.raises(Http404):
        comment_update_view(
            request,
            comment.id
        )
