import json
import pytest

from apps.blog.models import Comment
from apps.blog.views import comment_create_view


@pytest.mark.django_db
def test_user_can_create_comment(
    rf,
    user,
    other_user,
    post_factory,
):
    post = post_factory(other_user)

    request = rf.post(
        f"/blog/{post.id}/comments/create/",
        {
            "content": "Test comment"
        }
    )

    request.user = user

    response = comment_create_view(request, post.id)

    assert response.status_code == 200

    assert Comment.objects.filter(
        post=post,
        author=user,
        content="Test comment"
    ).exists()


@pytest.mark.django_db
def test_user_cannot_comment_own_post(
    rf,
    user,
    post_factory,
):
    post = post_factory(user)

    request = rf.post(
        f"/blog/{post.id}/comments/create/",
        {
            "content": "Own comment"
        }
    )

    request.user = user

    response = comment_create_view(request, post.id)

    assert response.status_code == 400

    data = json.loads(response.content)

    assert data["detail"] == (
        "You cannot comment your own post"
    )


@pytest.mark.django_db
def test_comment_create_invalid_form_returns_400(
    rf,
    user,
    other_user,
    post_factory,
):
    post = post_factory(other_user)

    request = rf.post(
        f"/blog/{post.id}/comments/create/",
        {
            "content": ""
        }
    )

    request.user = user

    response = comment_create_view(request, post.id)

    assert response.status_code == 400


@pytest.mark.django_db
def test_comment_create_returns_hx_trigger(
    rf,
    user,
    other_user,
    post_factory,
):
    post = post_factory(other_user)

    request = rf.post(
        f"/blog/{post.id}/comments/create/",
        {
            "content": "Test comment"
        }
    )

    request.user = user

    response = comment_create_view(request, post.id)

    assert response["HX-Trigger"] == "refreshMeta"


@pytest.mark.django_db
def test_comment_create_only_post_allowed(
    rf,
    user,
    other_user,
    post_factory,
):
    post = post_factory(other_user)

    request = rf.get(
        f"/blog/{post.id}/comments/create/"
    )

    request.user = user

    response = comment_create_view(request, post.id)

    assert response.status_code == 405
