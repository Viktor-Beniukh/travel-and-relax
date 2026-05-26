import pytest

from django.test import RequestFactory

from apps.blog.views import post_list_view, post_list_block_view


@pytest.mark.django_db
def test_post_list_view_renders_template_and_context(
    rf,
    monkeypatch,
    user,
):
    request = rf.get("/blog/?search=django")

    request.htmx = True

    def fake_service(request):
        return [], "django"

    monkeypatch.setattr(
        "apps.blog.views.get_posts_filters_data",
        fake_service
    )

    response = post_list_view(request)

    assert response.status_code == 200
    assert "django" in response.content.decode()


@pytest.mark.django_db
def test_post_list_block_view_paginates_posts(
    rf,
    post_factory,
    user,
):
    request = rf.get("/blog/block/?page=1")

    # create 5 posts
    posts = [post_factory(user) for _ in range(5)]

    response = post_list_block_view(request)

    content = response.content.decode()

    assert response.status_code == 200

    assert "posts-load-more" in content
    assert "posts-spinner" in content
