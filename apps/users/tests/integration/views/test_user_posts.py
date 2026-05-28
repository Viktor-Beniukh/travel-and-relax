import pytest

from django.contrib.auth import get_user_model
from django.urls import reverse

from apps.blog.models import Post

User = get_user_model()


@pytest.mark.django_db
def test_user_posts_view_requires_login(client):
    response = client.get(reverse("users:user_posts"))

    assert response.status_code == 302


@pytest.mark.django_db
def test_user_posts_view_returns_200(client, user):

    client.login(username=user.email, password="testpass123")

    response = client.get(reverse("users:user_posts"))

    assert response.status_code == 200


@pytest.mark.django_db
def test_user_posts_view_filters_by_owner(client, user):
    Post.objects.create(
        title="Test Post",
        content="Content for Test Post",
        owner=user,
    )

    Post.objects.create(
        title="Test Post 1",
        content="Content for Test Post 1",
        owner=user,
    )

    client.login(username=user.email, password="testpass123")

    response = client.get(reverse("users:user_posts"))

    posts = response.context["posts"]

    assert all(post.owner == user for post in posts)


@pytest.mark.django_db
def test_user_posts_view_pagination(client, user, user_post_factory):

    for i in range(7):
        user_post_factory(user=user, index=i)

    client.login(username=user.email, password="testpass123")

    response = client.get(reverse("users:user_posts"))

    page_obj = response.context["posts"]

    assert page_obj.paginator.per_page == 5
    assert len(page_obj.object_list) == 5
