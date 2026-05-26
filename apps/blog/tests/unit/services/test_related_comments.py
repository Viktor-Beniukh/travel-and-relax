import pytest

from apps.blog.services.comments_queryset_related import (
    get_related_comments_queryset
)


@pytest.mark.django_db
class TestGetRelatedCommentsQueryset:
    def test_returns_only_approved_comments_ordered(
        self,
        post_factory,
        post_comment_factory,
        user,
        other_user,
        another_user
    ):
        post = post_factory(user=user)

        comment1 = post_comment_factory(
            post=post,
            other_user=another_user,
            is_approved=True,
        )

        comment2 = post_comment_factory(
            post=post,
            other_user=other_user,
            is_approved=False,
        )

        comment3 = post_comment_factory(
            post=post,
            other_user=other_user,
            is_approved=True,
        )

        # make different times
        comment1.created_at = comment1.created_at.replace(year=2020)
        comment1.save()

        comment3.created_at = comment3.created_at.replace(year=2021)
        comment3.save()

        queryset = get_related_comments_queryset(post)

        results = list(queryset)

        # only approved
        assert comment2 not in results
        assert comment1 in results
        assert comment3 in results

        # checking order_by DESC
        assert results[0] == comment3
        assert results[1] == comment1
