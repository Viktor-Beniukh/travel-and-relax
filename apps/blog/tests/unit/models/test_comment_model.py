import pytest

from apps.blog.models import Comment


@pytest.mark.django_db
class TestCommentModel:

    def test_str_comment(self, other_user, post):
        comment = Comment.objects.create(
            post=post,
            author=other_user,
            content="Test Content"
        )

        assert str(comment) == f"{comment.post.title} - {comment.author} {comment.created_at}"
