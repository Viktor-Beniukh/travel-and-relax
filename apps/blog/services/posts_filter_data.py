from django.db.models import Count, Q

from apps.blog.models import Post
from apps.destinations.helpers.filter_helper import apply_search


def get_posts_filters_data(request):
    search_query = request.GET.get("search", "").strip()

    queryset = (
        Post.objects.filter(is_published=True)
        .select_related("owner")
        .annotate(
            likes_count=Count("likes", distinct=True),
            comments_count=Count(
                "post_comments",
                filter=Q(post_comments__is_approved=True),
                distinct=True),
        )
    )

    queryset = apply_search(
        queryset=queryset,
        search_query=search_query,
        fields=["title"]
    )

    queryset = queryset.order_by("-published_at")

    return queryset, search_query
