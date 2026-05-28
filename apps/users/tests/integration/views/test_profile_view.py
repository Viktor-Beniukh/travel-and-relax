import pytest

from django.contrib.auth import get_user_model
from django.urls import reverse

from apps.users.models import Profile

User = get_user_model()


@pytest.mark.django_db
def test_profile_view_requires_login(client):
    response = client.get(reverse("users:profile"))

    # login_required → redirect to login page
    assert response.status_code == 302


@pytest.mark.django_db
def test_profile_view_creates_profile_if_not_exists(client):
    user = User.objects.create_user(
        username="testuser",
        email="test@test.com",
        password="testpass123",
    )

    client.login(username="test@test.com", password="testpass123")

    client.get(reverse("users:profile"))

    profile = Profile.objects.get(user=user)

    assert profile is not None


@pytest.mark.django_db
def test_profile_view_does_not_duplicate_profile(client):
    user = User.objects.create_user(
        username="testuser",
        email="test@test.com",
        password="testpass123",
    )

    client.login(username="test@test.com", password="testpass123")

    client.get(reverse("users:profile"))
    client.get(reverse("users:profile"))

    assert Profile.objects.filter(user=user).count() == 1


@pytest.mark.django_db
def test_profile_view_returns_200(client):
    User.objects.create_user(
        username="testuser",
        email="test@test.com",
        password="testpass123",
    )

    client.login(username="test@test.com", password="testpass123")

    response = client.get(reverse("users:profile"))

    assert response.status_code == 200


@pytest.mark.django_db
def test_profile_view_context_contains_profile(client):
    user = User.objects.create_user(
        username="testuser",
        email="test@test.com",
        password="testpass123",
    )

    client.login(username="test@test.com", password="testpass123")

    response = client.get(reverse("users:profile"))

    assert "profile" in response.context
    assert response.context["profile"].user == user
