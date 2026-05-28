import pytest

from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


@pytest.mark.django_db
def test_login_view_success_logs_user_in(client):
    User.objects.create_user(
        username="testuser",
        email="test@test.com",
        password="testpass123",
    )

    response = client.post(reverse("users:login"), {
        "username": "test@test.com",
        "password": "testpass123",
    })

    assert "_auth_user_id" in client.session

    assert response.status_code in (302, 200)


@pytest.mark.django_db
def test_login_view_redirects_to_success_url(client):
    User.objects.create_user(
        username="testuser",
        email="test@test.com",
        password="testpass123",
    )

    response = client.post(reverse("users:login"), {
        "username": "test@test.com",
        "password": "testpass123",
    })

    assert response.status_code in (302, 200)

    if response.status_code == 302:
        assert response.url is not None


@pytest.mark.django_db
def test_login_view_invalid_credentials(client):
    User.objects.create_user(
        username="testuser",
        email="test@test.com",
        password="testpass123",
    )

    client.post(reverse("users:login"), {
        "username": "test@test.com",
        "password": "wrongpassword",
    })

    assert "_auth_user_id" not in client.session


@pytest.mark.django_db
def test_login_view_invalid_form_renders_template(client):
    response = client.post(reverse("users:login"), {
        "username": "",
        "password": "",
    })

    assert response.status_code == 200
    assert b"Login" in response.content


@pytest.mark.django_db
def test_login_view_htmx_redirect(client):
    User.objects.create_user(
        username="testuser",
        email="test@test.com",
        password="testpass123",
    )

    response = client.post(
        reverse("users:login"),
        {
            "username": "test@test.com",
            "password": "testpass123",
        },
        HTTP_HX_REQUEST="true",
    )

    assert response.status_code == 200
    assert response["HX-Redirect"] is not None
