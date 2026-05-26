import pytest

from apps.blog.models import Post


@pytest.mark.django_db
class TestPostModel:

    def test_slug_is_generated_automatically(self, user):
        post = Post.objects.create(
            title="United States",
            owner=user
        )

        assert post.slug == "united-states"

    def test_str_returns_title(self, user):
        post = Post.objects.create(
            title="United States",
            owner=user
        )

        assert str(post) == "United States"
