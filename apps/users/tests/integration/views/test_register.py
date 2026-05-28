import pytest

from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


@pytest.mark.django_db
def test_register_view_creates_user_and_logs_in(client):
    response = client.post(reverse("users:register"), {
        "username": "testuser",
        "email": "test@test.com",
        "password1": "testpass123",
        "password2": "testpass123",
    })

    assert User.objects.filter(username="testuser").exists()
    assert response.status_code in (200, 302)


@pytest.mark.django_db
def test_register_view_logs_user_in(client):
    client.post(reverse("users:register"), {
        "username": "testuser",
        "email": "test@test.com",
        "password1": "testpass123",
        "password2": "testpass123",
    })

    assert "_auth_user_id" in client.session


@pytest.mark.django_db
def test_register_view_invalid_form_does_not_create_user(client):
    client.post(reverse("users:register"), {
        "username": "",
        "password1": "123",
        "password2": "456",
    })

    assert not User.objects.filter(username="").exists()


@pytest.mark.django_db
def test_register_view_htmx_branch(client):
    response = client.post(
        reverse("users:register"),
        {
            "username": "testuser",
            "email": "test@test.com",
            "password1": "testpass123",
            "password2": "testpass123",
        },
        HTTP_HX_REQUEST="true",
    )

    assert response.status_code in (200, 302)
