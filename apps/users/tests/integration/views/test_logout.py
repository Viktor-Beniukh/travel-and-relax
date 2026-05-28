import pytest

from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


@pytest.mark.django_db
def test_logout_view_redirects_user(client):
    User.objects.create_user(
        username="testuser",
        email="test@test.com",
        password="testpass123",
    )

    client.login(username="test@test.com", password="testpass123")

    response = client.post(reverse("users:logout"))

    # user must be logout
    assert "_auth_user_id" not in client.session

    # redirect to home
    assert response.status_code in (302, 200)


@pytest.mark.django_db
def test_logout_view_adds_message(client):
    User.objects.create_user(
        username="testuser",
        email="test@test.com",
        password="testpass123",
    )

    client.login(username="test@test.com", password="testpass123")

    response = client.post(reverse("users:logout"))

    # messages save in cookies/session
    messages = list(response.wsgi_request._messages)

    assert any("logged out successfully" in str(m) for m in messages)


@pytest.mark.django_db
def test_logout_view_htmx_returns_home_template(client):
    User.objects.create_user(
        username="testuser",
        email="test@test.com",
        password="testpass123",
    )

    client.login(username="test@test.com", password="testpass123")

    response = client.post(
        reverse("users:logout"),
        HTTP_HX_REQUEST="true",
    )

    # HTMX branch not redirect
    assert response.status_code == 200

    # push URL must be in headers
    assert "HX-Push-Url" in response


@pytest.mark.django_db
def test_logout_view_logs_user_out(client):
    User.objects.create_user(
        username="testuser",
        email="test@test.com",
        password="testpass123",
    )

    client.login(username="test@test.com", password="testpass123")

    client.post(reverse("users:logout"))

    assert not client.session.get("_auth_user_id")
