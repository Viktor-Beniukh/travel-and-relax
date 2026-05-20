import json
import logging
import os

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import JsonResponse, HttpResponseNotAllowed, HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse, reverse_lazy

from apps.blog.forms import PostForm, CommentForm
from apps.blog.models import Post, PostLike, Comment
from apps.blog.services.comments_queryset_related import get_related_comments_queryset
from apps.blog.services.post_related import (
    get_related_post,
    get_related_post_for_comments
)
from apps.blog.services.posts_filter_data import get_posts_filters_data
from apps.blog.services.render_comment_form_helper import render_comment_form_response
from apps.main.services.htmx_utils import render_with_htmx

logger = logging.getLogger(__name__)


def post_list_view(request):
    _, search_query = get_posts_filters_data(request=request)

    context = {
        "title": "Travel & Relax - Blog",
        "page_name": "Blog",

        # filters state
        "search_query": search_query,
    }

    return render_with_htmx(
        request=request,
        template_name="apps/blog/post_list.html",
        context=context
    )


def post_list_block_view(request):
    posts_queryset, _ = get_posts_filters_data(request=request)

    paginator = Paginator(posts_queryset, 3)

    page_number = request.GET.get("page")

    page = paginator.get_page(page_number)

    context = {
        "posts": page.object_list,
        "page": page,

        # load more
        "hx_url": reverse("blog:posts_block"),
        "load_more_id": "posts-load-more",
        "spinner_id": "posts-spinner",
        "button_text": "Show more posts"
    }

    return render(
        request=request,
        template_name="apps/blog/includes/post_block.html",
        context=context
    )


@login_required
def post_create_view(request):
    form = PostForm(request.POST or None, request.FILES or None)
    success_url = reverse_lazy("blog:post_list")

    if request.method == "POST":
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()

            # HTMX
            if request.htmx:
                _, search_query = get_posts_filters_data(request=request)

                context = {
                    "title": "Travel & Relax - Blog",
                    "page_name": "Blog",
                    "search_query": search_query,
                }

                return render_with_htmx(
                    request=request,
                    template_name="apps/blog/post_list.html",
                    context=context,
                    push_url=success_url,
                    full_page_on_htmx=True,
                )

            # Normal request
            return redirect(success_url)
        # ❌ form invalid
        else:
            logger.error(f"Post creation error: {form.errors}")

    # GET or invalid form
    context = {
        "title": "Travel & Relax - Add Post",
        "page_name": "Add Post",
        "form": form,
    }

    return render_with_htmx(
        request=request,
        template_name="apps/blog/post_create_form.html",
        context=context
    )


@login_required
def post_update_view(request, post_slug: str):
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
        owner=request.user
    )

    success_url = reverse_lazy("blog:post_detail", args=[post_slug])

    if request.method == "POST":
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()

            # HTMX
            if request.htmx:
                context = {
                    "title": f"Travel & Relax - {post.title}",
                    "page_name": "Blog",
                    "post": post
                }

                return render_with_htmx(
                    request=request,
                    template_name="apps/blog/post_detail.html",
                    context=context,
                    push_url=success_url,
                    full_page_on_htmx=True,
                )

            # Normal request
            return redirect(success_url)
        # ❌ form invalid
        else:
            logger.error(f"Post edition error: {form.errors}")

    # GET or invalid form
    form = PostForm(instance=post)
    context = {
        "title": "Travel & Relax - Edit Post",
        "page_name": "Edit Post",
        "form": form,
        "post": post,
    }

    return render_with_htmx(
        request=request,
        template_name="apps/blog/post_update_form.html",
        context=context
    )


@login_required
def post_delete_view(request, post_slug: str):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    post = get_object_or_404(
        Post, slug=post_slug, owner=request.user
    )
    success_url = reverse_lazy("blog:post_list")

    image_dir = None

    if post.image:
        image_dir = os.path.dirname(post.image.path)

    post.delete()

    # delete empty image directory
    if image_dir:
        try:
            os.rmdir(image_dir)
        except OSError:
            pass

    response = HttpResponse()
    response["HX-Redirect"] = success_url

    return response


@login_required
def toggle_post_like_view(request, post_id: int):

    if request.method != "POST":
        return JsonResponse(
            {"detail": "Method not allowed"},
            status=405,
        )

    post = get_object_or_404(Post, id=post_id)

    if post.owner == request.user:
        return JsonResponse(
            {"detail": "You cannot like your own post"},
            status=400,
        )

    like_qs = PostLike.objects.filter(
        post=post,
        user=request.user,
    )

    if like_qs.exists():
        like_qs.delete()
        is_liked = False
    else:
        PostLike.objects.create(
            post=post,
            user=request.user,
        )
        is_liked = True

    return JsonResponse({
        "is_liked": is_liked,
        "likes_count": post.likes.count(),
    })


def post_detail_view(request, post_slug: str):
    post = get_related_post(post_slug=post_slug)

    context = {
        "title": f"Travel & Relax - {post.title}",
        "page_name": "Blog",
        "post": post,
        "form": CommentForm()
    }

    return render_with_htmx(
        request=request,
        template_name="apps/blog/post_detail.html",
        context=context
    )


def get_post_comments_view(request, post_id: int):
    post = get_related_post_for_comments(post_id=post_id)

    comments_queryset = get_related_comments_queryset(post=post)

    paginator = Paginator(comments_queryset, 5)

    page_number = request.GET.get("page")

    comments = paginator.get_page(page_number)

    return render(
        request=request,
        template_name="apps/blog/includes/post_comments_block.html",
        context={
            "comments": comments,
            "post": post,
        }
    )


@login_required
def comment_create_view(request, post_id: int):
    post_owner = get_object_or_404(Post, id=post_id)

    if post_owner.owner == request.user:
        return JsonResponse(
            {"detail": "You cannot comment your own post"},
            status=400,
        )

    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    form = CommentForm(request.POST)
    if form.is_valid():
        form.save(commit=False)
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post_owner
        comment.save()

        post = get_related_post_for_comments(post_id=post_id)

        comments_queryset = get_related_comments_queryset(post=post)

        paginator = Paginator(comments_queryset, 5)

        page_number = request.GET.get("page")

        comments = paginator.get_page(page_number)

        context = {
            "comments": comments,
            "post": post,
        }

        response = render(
            request=request,
            template_name="apps/blog/includes/post_comments_block.html",
            context=context
        )

        response["HX-Trigger"] = "refreshMeta"

        return response

    return JsonResponse({"error": form.errors}, status=400)


def post_meta_view(request, post_id):
    post = get_related_post_for_comments(post_id=post_id)

    return render(
        request=request,
        template_name="apps/blog/partials/post_meta.html",
        context={"post": post}
    )


@login_required
def comment_update_view(request, comment_id: int):
    comment = get_object_or_404(
        Comment, id=comment_id, author=request.user
    )

    if request.method == "POST":
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()

            response = render(
                request=request,
                template_name="apps/blog/partials/comment_card.html",
                context={"comment": comment},
            )

            response["HX-Trigger"] = json.dumps({
                "commentUpdated": {
                    "comment_id": comment.id,
                }
            })

            return response

        return render_comment_form_response(
            request=request, form=form, comment=comment
        )

    form = CommentForm(instance=comment)

    return render_comment_form_response(
        request=request, form=form, comment=comment
    )


@login_required
def comment_delete_view(request, comment_id: int):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    comment = get_object_or_404(
        Comment, id=comment_id, author=request.user
    )
    post_comment = comment.post
    comment.delete()

    post = get_related_post_for_comments(post_id=post_comment.id)

    comments_queryset = get_related_comments_queryset(post=post)

    paginator = Paginator(comments_queryset, 5)

    page_number = request.GET.get("page")

    comments = paginator.get_page(page_number)

    context = {
        "comments": comments,
        "post": post,
    }

    response = render(
        request=request,
        template_name="apps/blog/includes/post_comments_block.html",
        context=context
    )

    response["HX-Trigger"] = "refreshMeta"

    return response
