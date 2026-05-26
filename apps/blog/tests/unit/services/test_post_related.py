import pytest

from django.http import Http404

from apps.blog.services.post_related import (
    get_related_post,
    get_related_post_for_comments
)


from apps.blog.models import PostLike


@pytest.mark.django_db
class TestGetRelatedPostService:
    def test_returns_post_with_annotations(
        self,
        post_factory,
        another_user,
        other_user,
        post_comment_factory,
        user
    ):
        post = post_factory(user=user)

        PostLike.objects.create(
            post=post,
            user=other_user
        )

        PostLike.objects.create(
            post=post,
            user=another_user
        )

        post_comment_factory(post=post, other_user=other_user)
        approved_comment = post_comment_factory(post=post, other_user=another_user)
        approved_comment.is_approved = True
        approved_comment.save()

        result = get_related_post(post.slug)

        assert result == post
        assert result.likes_count == 2
        assert result.comments_count == 1

    def test_raises_404_when_post_not_exists(self):
        with pytest.raises(Http404):
            get_related_post("wrong-slug")


@pytest.mark.django_db
class TestGetRelatedPostForCommentsService:
    def test_returns_post_with_comments_count(
        self,
        post_factory,
        post_comment_factory,
        user,
        other_user
    ):
        post = post_factory(user=user)

        post_comment_factory(
            post=post,
            is_approved=True,
            other_user=other_user
        )
        post_comment_factory(
            post=post,
            is_approved=False,
            other_user=other_user
        )

        result = get_related_post_for_comments(post.id)

        assert result == post
        assert result.comments_count == 1

    def test_raises_404_when_post_not_exists(self):
        with pytest.raises(Http404):
            get_related_post_for_comments(999999)
