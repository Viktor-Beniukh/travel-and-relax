from django.urls import path

from apps.blog import views

app_name = "blog"

urlpatterns = [
    path("posts/", views.post_list_view, name="post_list"),
    path("posts/block/", views.post_list_block_view, name="posts_block"),
    path("create-post/", views.post_create_view, name="post_create"),
    path(
        "posts/<int:post_id>/like/",
        views.toggle_post_like_view,
        name="toggle_post_like",
    ),
    path(
        "posts/<int:post_id>/comments/",
        views.get_post_comments_view,
        name="post_comments_block"
    ),
    path(
        "posts/<int:post_id>/comments/add/",
        views.comment_create_view,
        name="comment_create"
    ),
    path(
        "posts/comment/<int:comment_id>/update/",
        views.comment_update_view,
        name="comment_update"
    ),
    path(
        "posts/comment/<int:comment_id>/delete/",
        views.comment_delete_view,
        name="comment_delete"
    ),
    path(
        "posts/<int:post_id>/post-meta/",
        views.post_meta_view,
        name="post_meta"
    ),
    path(
        "posts/<str:post_slug>/",
        views.post_detail_view,
        name="post_detail",
    ),
    path(
        "posts/<str:post_slug>/edit/",
        views.post_update_view,
        name="post_update",
    ),
    path(
        "posts/<str:post_slug>/delete/",
        views.post_delete_view,
        name="post_delete"
    ),
]
