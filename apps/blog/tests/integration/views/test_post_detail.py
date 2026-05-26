import pytest

from unittest.mock import patch

from django.http import Http404

from apps.blog.views import post_detail_view


@pytest.mark.django_db
def test_post_detail_view_returns_page(
    rf,
    user,
    post_factory,
):
    post = post_factory(user)

    request = rf.get(f"/blog/{post.slug}/")
    request.htmx = False

    response = post_detail_view(request, post.slug)

    assert response.status_code == 200

    content = response.content.decode()

    assert post.title in content
    assert "Blog" in content


@pytest.mark.django_db
def test_post_detail_view_raises_404_for_invalid_slug(rf):
    request = rf.get("/blog/wrong-slug/")
    request.htmx = False

    with pytest.raises(Http404):
        post_detail_view(request, "wrong-slug")


@pytest.mark.django_db
@patch("apps.blog.views.get_related_post")
def test_post_detail_view_calls_service(
    mock_service,
    rf,
    user,
    post_factory,
):
    post = post_factory(user)

    mock_service.return_value = post

    request = rf.get(f"/blog/{post.slug}/")
    request.htmx = False

    response = post_detail_view(request, post.slug)

    assert response.status_code == 200

    mock_service.assert_called_once_with(
        post_slug=post.slug
    )
