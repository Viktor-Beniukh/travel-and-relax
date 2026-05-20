from django.db.models import Count, Q
from django.shortcuts import get_object_or_404

from apps.blog.models import Post


def get_related_post(post_slug: str):
    post = get_object_or_404(
        Post.objects
        .select_related("owner")
        .annotate(
            likes_count=Count("likes", distinct=True),
            comments_count=Count(
                "post_comments",
                filter=Q(post_comments__is_approved=True),
                distinct=True
            ),
        ),
        slug=post_slug,
    )

    return post


def get_related_post_for_comments(post_id: int):
    post = get_object_or_404(
        Post.objects
        .select_related("owner")
        .annotate(
            comments_count=Count(
                "post_comments",
                filter=Q(post_comments__is_approved=True),
                distinct=True
            ),
        ),
        id=post_id,
    )

    return post
