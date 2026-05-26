import pytest

from django.http import Http404

from apps.blog.models import Comment
from apps.blog.views import comment_delete_view


@pytest.mark.django_db
def test_user_can_delete_comment(
    rf,
    post_comment_factory,
    other_user,
    post
):
    comment = post_comment_factory(other_user=other_user, post=post)

    request = rf.post(
        f"/comments/{comment.id}/delete/"
    )

    request.user = other_user

    response = comment_delete_view(
        request,
        comment.id
    )

    assert response.status_code == 200

    assert not Comment.objects.filter(
        id=comment.id
    ).exists()


@pytest.mark.django_db
def test_comment_delete_returns_hx_trigger(
    rf,
    post_comment_factory,
    other_user,
    post
):
    comment = post_comment_factory(other_user=other_user, post=post)

    request = rf.post(
        f"/comments/{comment.id}/delete/"
    )

    request.user = other_user

    response = comment_delete_view(
        request,
        comment.id
    )

    assert response["HX-Trigger"] == "refreshMeta"


@pytest.mark.django_db
def test_comment_delete_forbidden_for_another_user(
    rf,
    post_comment_factory,
    other_user,
    another_user,
    post
):
    comment = post_comment_factory(other_user=other_user, post=post)

    request = rf.post(
        f"/comments/{comment.id}/delete/"
    )

    request.user = another_user

    with pytest.raises(Http404):
        comment_delete_view(
            request,
            comment.id
        )


@pytest.mark.django_db
def test_comment_delete_only_post_allowed(
    rf,
    post_comment_factory,
    other_user,
    post
):
    comment = post_comment_factory(other_user=other_user, post=post)

    request = rf.get(
        f"/comments/{comment.id}/delete/"
    )

    request.user = other_user

    response = comment_delete_view(
        request,
        comment.id
    )

    assert response.status_code == 405
