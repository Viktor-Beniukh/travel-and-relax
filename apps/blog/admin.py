from django.contrib import admin
from django.utils.html import format_html

from apps.blog.models import Post, Comment, PostLike


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "owner",
        "published_at",
        "is_published",
        "image_show",
        "id"
    )
    readonly_fields = ("owner", "published_at", "updated_at")
    list_filter = ("owner", "published_at", "is_published",)
    search_fields = (
        "title",
        "owner__username",
        "owner__email",
        "owner__first_name",
        "owner__last_name"
    )
    list_editable = ("is_published",)
    prepopulated_fields = {"slug": ("title",)}
    ordering = ("-published_at",)
    date_hierarchy = "published_at"

    def image_show(self, obj):
        if obj.image:
            return format_html(
                "<img src='{}' width='30' />",
                obj.image.url
            )
        return "None"

    image_show.short_description = "Poster"


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("post", "author", "created_at", "id")
    readonly_fields = ("author", "post", "created_at", "updated_at")
    list_filter = ("created_at", "author", "post")
    search_fields = (
        "post__title",
        "author__username",
        "author__email",
        "author__first_name",
        "author__last_name"
    )
    ordering = ("-created_at",)
    date_hierarchy = "created_at"


@admin.register(PostLike)
class PostLikeAdmin(admin.ModelAdmin):
    list_display = ("post", "user", "created_at",)
    readonly_fields = ("post", "user", "created_at",)
    list_filter = ("created_at", "user", "post")
    search_fields = (
        "post__title",
        "user__username",
        "user__email",
        "user__first_name",
        "user__last_name"
    )
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
