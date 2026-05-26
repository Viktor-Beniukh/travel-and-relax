import pytest

from apps.blog.models import Post, Comment


@pytest.fixture
def post(db, user):
    return Post.objects.create(
        title="Test Title",
        owner=user,
        is_published=True
    )


@pytest.fixture
def post_factory():
    def create_post(user):
        return Post.objects.create(
            title="Test Post",
            owner=user,
            is_published=True
        )

    return create_post


@pytest.fixture
def post_comment_factory():
    def create_comment(post, other_user, is_approved=False):
        return Comment.objects.create(
            post=post,
            author=other_user,
            is_approved=is_approved
        )

    return create_comment
