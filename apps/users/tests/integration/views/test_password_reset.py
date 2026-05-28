import pytest

from unittest.mock import patch

from django.urls import reverse
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes


@pytest.mark.django_db
def test_password_reset_done_view(client):
    response = client.get(reverse("users:password_reset_done"))

    assert response.status_code == 200
    assert response.context["page_name"] == "Reset Password"


@pytest.mark.django_db
def test_password_reset_done_view_template(client):
    response = client.get(reverse("users:password_reset_done"))

    templates = [t.name for t in response.templates if t.name]

    assert "apps/users/auth/password_reset_done.html" in templates


@pytest.mark.django_db
def test_password_reset_view_get(client):
    response = client.get(reverse("users:reset_password"))

    assert response.status_code == 200
    assert "form" in response.context


@pytest.mark.django_db
def test_password_reset_view_post_invalid_email(client):
    response = client.post(
        reverse("users:reset_password"),
        {"email": "notfound@example.com"},
    )

    # Django intentionally behaves like success
    assert response.status_code in [200, 302]


@pytest.mark.django_db
def test_password_reset_view_post_valid_email(client, user):
    user.set_password("testpass123")
    user.save()

    response = client.post(
        reverse("users:reset_password"),
        {"email": user.email},
    )

    assert response.status_code in [302, 200]


@pytest.mark.django_db
def test_password_reset_view_redirect(client, user):
    user.set_password("testpass123")
    user.save()

    response = client.post(
        reverse("users:reset_password"),
        {"email": user.email},
    )

    assert response.status_code in [302, 200]
    assert reverse("users:password_reset_done") in (
        response.url or ""
    )


@pytest.mark.django_db
def test_password_reset_view_htmx(client, user):
    user.set_password("testpass123")
    user.save()

    response = client.post(
        reverse("users:reset_password"),
        {"email": user.email},
        HTTP_HX_REQUEST="true",
    )

    templates = [t.name for t in response.templates if t.name]

    assert "apps/users/auth/password_reset_done.html" in templates


@pytest.mark.django_db
@patch("django.contrib.auth.forms.PasswordResetForm.save")
def test_password_reset_email_called(mock_save, client, user):
    user.set_password("testpass123")
    user.save()

    client.post(
        reverse("users:reset_password"),
        {"email": user.email},
    )

    assert mock_save.called


@pytest.mark.django_db
def test_password_reset_complete_view(client):
    response = client.get(reverse("users:password_reset_complete"))

    assert response.status_code == 200


@pytest.mark.django_db
def test_password_reset_complete_template(client):
    response = client.get(reverse("users:password_reset_complete"))

    templates = [t.name for t in response.templates if t.name]

    assert "apps/users/auth/password_reset_complete.html" in templates


@pytest.mark.django_db
def test_password_reset_confirm_invalid_link(client):
    response = client.get(
        reverse(
            "users:password_reset_confirm",
            kwargs={
                "uidb64": "invalid",
                "token": "invalid",
            },
        )
    )

    assert response.status_code == 200
    assert response.context["validlink"] is False
    assert response.context["form"] is None


@pytest.mark.django_db
def test_password_reset_confirm_get_valid(client, user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)

    response = client.get(
        reverse(
            "users:password_reset_confirm",
            kwargs={"uidb64": uid, "token": token},
        )
    )

    assert response.status_code == 200
    assert response.context["validlink"] is True
    assert response.context["form"] is not None


@pytest.mark.django_db
def test_password_reset_confirm_post_success(client, user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)

    response = client.post(
        reverse(
            "users:password_reset_confirm",
            kwargs={"uidb64": uid, "token": token},
        ),
        {
            "new_password1": "NewStrongPass123!",
            "new_password2": "NewStrongPass123!",
        },
    )

    user.refresh_from_db()

    assert user.check_password("NewStrongPass123!")
    assert response.status_code in [302, 200]


@pytest.mark.django_db
def test_password_reset_confirm_redirect(client, user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)

    response = client.post(
        reverse(
            "users:password_reset_confirm",
            kwargs={"uidb64": uid, "token": token},
        ),
        {
            "new_password1": "NewStrongPass123!",
            "new_password2": "NewStrongPass123!",
        },
    )

    assert response.status_code in [302, 200]
    assert reverse("users:password_reset_complete") in (
        response.url or ""
    )


@pytest.mark.django_db
def test_password_reset_confirm_password_mismatch(client, user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)

    response = client.post(
        reverse(
            "users:password_reset_confirm",
            kwargs={"uidb64": uid, "token": token},
        ),
        {
            "new_password1": "Pass12345!",
            "new_password2": "Different12345!",
        },
    )

    assert response.status_code == 200
    assert response.context["form"].errors
