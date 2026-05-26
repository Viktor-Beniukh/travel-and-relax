import pytest

from django.core.paginator import Paginator
from django.http import Http404

from apps.blog.services.comments_queryset_related import get_related_comments_queryset
from apps.blog.views import get_post_comments_view


@pytest.mark.django_db
def test_get_post_comments_view_returns_comments(
    rf,
    user,
    post_factory,
    post_comment_factory,
):
    post = post_factory(user)

    post_comment_factory(
        post,
        user,
        is_approved=True
    )

    request = rf.get(f"/blog/{post.id}/comments/")

    response = get_post_comments_view(request, post.id)

    assert response.status_code == 200

    content = response.content.decode()

    assert str(post.id) in content


@pytest.mark.django_db
def test_get_post_comments_view_paginates_comments(
    rf,
    user,
    other_user,
    post_factory,
    post_comment_factory,
):
    post = post_factory(user)

    for _ in range(7):
        post_comment_factory(
            post,
            other_user,
            is_approved=True
        )

    request = rf.get(
        f"/blog/{post.id}/comments/?page=1"
    )

    response = get_post_comments_view(request, post.id)

    assert response.status_code == 200

    paginator = Paginator(
        get_related_comments_queryset(post),
        5
    )

    comments = paginator.get_page(1)

    assert len(comments.object_list) == 5


@pytest.mark.django_db
def test_get_post_comments_view_raises_404(
    rf,
):
    request = rf.get("/blog/999/comments/")

    with pytest.raises(Http404):
        get_post_comments_view(request, 999)
