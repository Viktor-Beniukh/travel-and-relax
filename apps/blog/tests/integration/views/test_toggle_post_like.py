import json
import pytest

from apps.blog.models import PostLike
from apps.blog.views import toggle_post_like_view


@pytest.mark.django_db
def test_user_can_like_post(
    rf,
    user,
    other_user,
    post_factory,
):
    post = post_factory(other_user)

    request = rf.post(f"/blog/{post.id}/like/")
    request.user = user

    response = toggle_post_like_view(request, post.id)

    assert response.status_code == 200

    assert PostLike.objects.filter(
        post=post,
        user=user
    ).exists()

    data = json.loads(response.content)

    assert data["is_liked"] is True
    assert data["likes_count"] == 1


@pytest.mark.django_db
def test_user_can_unlike_post(
    rf,
    user,
    other_user,
    post_factory,
):
    post = post_factory(other_user)

    PostLike.objects.create(
        post=post,
        user=user
    )

    request = rf.post(f"/blog/{post.id}/like/")
    request.user = user

    response = toggle_post_like_view(request, post.id)

    assert response.status_code == 200

    assert not PostLike.objects.filter(
        post=post,
        user=user
    ).exists()

    data = json.loads(response.content)

    assert data["is_liked"] is False
    assert data["likes_count"] == 0


@pytest.mark.django_db
def test_user_cannot_like_own_post(
    rf,
    user,
    post_factory,
):
    post = post_factory(user)

    request = rf.post(f"/blog/{post.id}/like/")
    request.user = user

    response = toggle_post_like_view(request, post.id)

    assert response.status_code == 400

    data = json.loads(response.content)

    assert data["detail"] == "You cannot like your own post"

    assert not PostLike.objects.filter(
        post=post,
        user=user
    ).exists()


@pytest.mark.django_db
def test_toggle_post_like_only_post_allowed(
    rf,
    user,
    other_user,
    post_factory,
):
    post = post_factory(other_user)

    request = rf.get(f"/blog/{post.id}/like/")
    request.user = user

    response = toggle_post_like_view(request, post.id)

    assert response.status_code == 405
