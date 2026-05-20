from django.contrib.auth import get_user_model

from apps.admin_crm.services.get_pages_helper import get_filtered_page
from apps.blog.models import Post, Comment

User = get_user_model()


def get_users():
    return (
        User.objects.filter(
            id__in=Comment.objects.values_list("author_id", flat=True)
        )
        .distinct()
        .order_by("first_name", "last_name")
        .only("id", "first_name", "last_name")
    )


def get_posts():
    return (
        Post.objects.select_related("owner")
        .only("id", "title", "owner")
    )


def get_comments_page(request):
    return get_filtered_page(
        request=request,
        model=Comment,
        select_related=(
            "author", "post"
        ),
        search_fields=(
            "author__username",
            "author__email",
            "content",
        ),
        filters_config={
            "user": {"field": "user_id", "type": "int"},
            "post": {"field": "post_id", "type": "int"},
            "is_approved": {"field": "is_approved", "type": "bool"},

        },
        sort_map={
            "created_desc": "-created_at",
            "created_asc": "created_at",
        },
        context_object_name="comments",
        default_sort="-created_at"
    )


def get_comments_context(request):
    return {
        **get_comments_page(request=request),
        "users": get_users(),
        "posts": get_posts(),
    }
