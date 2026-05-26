import pytest

from unittest.mock import patch

from django.test import RequestFactory

from apps.blog.models import Post
from apps.blog.views import post_create_view


@pytest.mark.django_db
def test_post_create_get_returns_form(rf, user):
    request = rf.get("/blog/create/")
    request.htmx = True

    request.user = user

    response = post_create_view(request)

    assert response.status_code == 200
    assert "Add Post" in response.content.decode()


@pytest.mark.django_db
def test_post_create_valid_redirects(rf, user):
    request = rf.post("/blog/create/", {
        "title": "Test post",
        "slug": "test-post",
        "is_published": True,
    })
    request.htmx = True
    request.user = user

    response = post_create_view(request)

    assert response.status_code == 200


@pytest.mark.django_db
def test_post_create_creates_post(rf, user):
    request = rf.post("/blog/create/", {
        "title": "Test post",
        "slug": "test-post",
        "content": "Some content here",
        "is_published": True,
    })
    request.htmx = True
    request.user = user

    post_create_view(request)

    post = Post.objects.get(slug="test-post")

    assert post.owner == user
    assert post.title == "Test post"


@pytest.mark.django_db
def test_post_create_invalid_returns_form(rf, user):
    request = rf.post("/blog/create/", {
        "title": "",
        "slug": "",
    })
    request.htmx = True
    request.user = user

    response = post_create_view(request)

    assert response.status_code == 200
    assert "error" in response.content.decode().lower()


@pytest.mark.django_db
@patch("apps.blog.views.get_posts_filters_data")
def test_post_create_htmx_returns_partial(
    mock_service,
    rf,
    user,
):
    mock_service.return_value = ([], "")

    request = rf.post("/blog/create/", {
        "title": "HTMX post",
        "slug": "htmx-post",
        "content": "Some content",
    })
    request.user = user

    request.htmx = True  # 🔥 important

    response = post_create_view(request)

    assert response.status_code == 200
    assert "Blog" in response.content.decode()
