import pytest

from django.http import Http404

from apps.blog.models import Post
from apps.blog.views import post_delete_view


@pytest.mark.django_db
def test_post_delete_only_post_allowed(
    rf,
    user,
    post_factory,
):
    post = post_factory(user)

    request = rf.get(f"/blog/{post.slug}/delete/")
    request.user = user

    response = post_delete_view(request, post.slug)

    assert response.status_code == 405


@pytest.mark.django_db
def test_post_delete_removes_post(
    rf,
    user,
    post_factory,
):
    post = post_factory(user)

    request = rf.post(f"/blog/{post.slug}/delete/")
    request.user = user

    response = post_delete_view(request, post.slug)

    assert response.status_code == 200

    assert not Post.objects.filter(id=post.id).exists()


@pytest.mark.django_db
def test_post_delete_returns_hx_redirect(
    rf,
    user,
    post_factory,
):
    post = post_factory(user)

    request = rf.post(f"/blog/{post.slug}/delete/")
    request.user = user

    response = post_delete_view(request, post.slug)

    assert response["HX-Redirect"]


@pytest.mark.django_db
def test_post_delete_forbidden_for_other_user(
    rf,
    user,
    other_user,
    post_factory,
):
    post = post_factory(other_user)

    request = rf.post(f"/blog/{post.slug}/delete/")
    request.user = user

    with pytest.raises(Http404):
        post_delete_view(request, post.slug)
