import pytest

from django.http import Http404

from apps.blog.views import post_meta_view


@pytest.mark.django_db
def test_post_meta_view_returns_response(
    rf,
    user,
    post_factory,
):
    post = post_factory(user)

    request = rf.get(f"/blog/{post.id}/meta/")

    response = post_meta_view(request, post.id)

    assert response.status_code == 200

    content = response.content.decode()

    assert str(post.id) in content


@pytest.mark.django_db
def test_post_meta_view_raises_404(
    rf,
):
    request = rf.get("/blog/999/meta/")

    with pytest.raises(Http404):
        post_meta_view(request, 999)
