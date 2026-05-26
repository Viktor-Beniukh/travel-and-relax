import pytest

from unittest.mock import patch

from django.http import Http404

from apps.blog.views import post_update_view


@pytest.mark.django_db
def test_post_update_get_returns_form(rf, user, post_factory):
    post = post_factory(user)

    request = rf.get(f"/blog/{post.slug}/edit/")
    request.htmx = True
    request.user = user

    response = post_update_view(request, post.slug)

    assert response.status_code == 200
    assert "Edit Post" in response.content.decode()


@pytest.mark.django_db
def test_post_update_valid_redirects(rf, user, post_factory):
    post = post_factory(user)

    request = rf.post(f"/blog/{post.slug}/edit/", {
        "title": "Updated title",
        "slug": post.slug,
        "content": "Updated content",
    })
    request.htmx = True

    request.user = user

    response = post_update_view(request, post.slug)

    assert response.status_code == 200


@pytest.mark.django_db
def test_post_update_updates_post(rf, user, post_factory):
    post = post_factory(user)

    request = rf.post(f"/blog/{post.slug}/edit/", {
        "title": "Updated title",
        "slug": post.slug,
        "content": "Updated content",
    })
    request.htmx = True

    request.user = user

    post_update_view(request, post.slug)

    post.refresh_from_db()

    assert post.title == "Updated title"


@pytest.mark.django_db
def test_post_update_invalid_returns_form(rf, user, post_factory):
    post = post_factory(user)

    request = rf.post(f"/blog/{post.slug}/edit/", {
        "title": "",
        "slug": post.slug,
    })
    request.htmx = True

    request.user = user

    response = post_update_view(request, post.slug)

    assert response.status_code == 200
    assert "Edit Post" in response.content.decode()


@pytest.mark.django_db
def test_post_update_forbidden_other_user(rf, user, other_user, post_factory):
    post = post_factory(other_user)

    request = rf.get(f"/blog/{post.slug}/edit/")
    request.user = user

    with pytest.raises(Http404):
        post_update_view(request, post.slug)


@pytest.mark.django_db
@patch("apps.blog.views.get_object_or_404")
def test_post_update_htmx_returns_detail(
    mock_get,
    rf,
    user,
    post_factory,
):
    post = post_factory(user)
    mock_get.return_value = post

    request = rf.post(f"/blog/{post.slug}/edit/", {
        "title": "Updated via HTMX",
        "slug": post.slug,
        "content": "Updated",
    })

    request.user = user
    request.htmx = True

    response = post_update_view(request, post.slug)

    assert response.status_code == 200
    assert "Travel & Relax" in response.content.decode()
