from django.contrib.auth import get_user_model

from apps.admin_crm.services.get_pages_helper import get_filtered_page
from apps.blog.models import Post

User = get_user_model()


def get_users():
    return (
        User.objects.filter(
            id__in=Post.objects.values_list("owner_id", flat=True)
        )
        .distinct()
        .order_by("first_name", "last_name")
        .only("id", "first_name", "last_name")
    )


def get_posts_page(request):
    return get_filtered_page(
        request=request,
        model=Post,
        select_related=(
            "owner",
        ),
        search_fields=(
            "owner__username",
            "owner__email",
            "title",
        ),
        filters_config={
            "user": {"field": "user_id", "type": "int"},
            "is_published": {"field": "is_published", "type": "bool"},

        },
        sort_map={
            "title_asc": "title",
            "title_desc": "-title",
            "published_desc": "-published_at",
            "published_asc": "published_at",
        },
        context_object_name="posts",
        default_sort="-published_at"
    )


def get_posts_context(request):
    return {
        **get_posts_page(request=request),
        "users": get_users(),
    }
