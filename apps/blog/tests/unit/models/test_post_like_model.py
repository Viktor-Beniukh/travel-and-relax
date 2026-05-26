import pytest

from apps.blog.models import PostLike


@pytest.mark.django_db
class TestPostLikeModel:

    def test_str_post_like(self, other_user, post):
        post_like = PostLike.objects.create(
            post=post,
            user=other_user
        )

        assert str(post_like) == f"{post_like.user} -> {post_like.post}"
