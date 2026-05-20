from apps.blog.models import Comment


def get_related_comments_queryset(post):
    queryset = (
        Comment.objects.filter(post=post, is_approved=True)
        .select_related("post", "author", "author__profile")
        .order_by("-created_at"))

    return queryset
