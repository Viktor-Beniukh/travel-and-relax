import pytest

from django.contrib.admin.sites import AdminSite
from django.core.files.uploadedfile import SimpleUploadedFile

from apps.blog.admin import PostAdmin
from apps.blog.models import Post


@pytest.mark.django_db
class TestPostAdmin:
    @pytest.fixture
    def post_admin(self):
        return PostAdmin(Post, AdminSite())

    def test_image_show_returns_image_html_when_image_exists(
        self, post_admin, user
    ):
        image = SimpleUploadedFile(
            name="test.jpg",
            content=b"file_content",
            content_type="image/jpeg"
        )

        post = Post.objects.create(
            title="Test post",
            slug="test-post",
            owner=user,
            image=image
        )

        result = post_admin.image_show(post)

        assert "<img" in result
        assert "width='30'" in result
        assert post.image.url in result

    def test_image_show_returns_none_when_no_image(
        self, post_admin, user
    ):
        post = Post.objects.create(
            title="Test post",
            slug="test-post-no-image",
            owner=user
        )

        result = post_admin.image_show(post)

        assert result == "None"
