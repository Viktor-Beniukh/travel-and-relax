import pytest

from django.test import RequestFactory

from apps.blog.services.posts_filter_data import (
    get_posts_filters_data
)
from apps.blog.models import PostLike


@pytest.mark.django_db
class TestGetPostsFiltersDataService:
    def test_returns_only_published_posts(
        self,
        post_factory,
        user,
        other_user,
    ):
        published_post = post_factory(user=user)

        unpublished_post = post_factory(user=other_user)
        unpublished_post.is_published = False
        unpublished_post.slug = "unpublished-post"
        unpublished_post.save()

        request = RequestFactory().get("/")

        queryset, search_query = get_posts_filters_data(request=request)

        assert published_post in queryset
        assert unpublished_post not in queryset
        assert search_query == ""

    def test_returns_filtered_posts_by_search(
        self,
        post_factory,
        user,
    ):
        post1 = post_factory(user=user)
        post1.title = "Python Django"
        post1.slug = "python-django"
        post1.save()

        post2 = post_factory(user)
        post2.title = "FastAPI Project"
        post2.slug = "fastapi-project"
        post2.save()

        request = RequestFactory().get(
            "/",
            {"search": "Django"}
        )

        queryset, search_query = get_posts_filters_data(request)

        assert post1 in queryset
        assert post2 not in queryset
        assert search_query == "Django"

    def test_returns_annotations(
        self,
        post_factory,
        post_comment_factory,
        user,
        other_user,
        another_user,
    ):
        post = post_factory(user)

        PostLike.objects.create(
            post=post,
            user=other_user
        )

        PostLike.objects.create(
            post=post,
            user=another_user
        )

        post_comment_factory(
            post,
            other_user,
            is_approved=True
        )

        post_comment_factory(
            post,
            another_user,
            is_approved=False
        )

        request = RequestFactory().get("/")

        queryset, _ = get_posts_filters_data(request)

        result = queryset.get(id=post.id)

        assert result.likes_count == 2
        assert result.comments_count == 1
