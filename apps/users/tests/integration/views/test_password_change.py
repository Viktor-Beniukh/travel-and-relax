import pytest

from django.urls import reverse
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.messages import get_messages


@pytest.mark.django_db
def test_password_success_view_requires_login(client):
    response = client.get(reverse("users:password_success"))

    assert response.status_code == 302


@pytest.mark.django_db
def test_password_success_view_get(client, user):
    client.force_login(user)

    response = client.get(reverse("users:password_success"))

    assert response.status_code == 200
    assert response.context["page_name"] == "Change Password"


@pytest.mark.django_db
def test_password_change_view_requires_login(client, user):
    response = client.get(
        reverse("users:password_change", kwargs={"pk": user.pk})
    )

    assert response.status_code == 302


@pytest.mark.django_db
def test_password_change_view_get(client, user):
    client.force_login(user)

    response = client.get(
        reverse("users:password_change", kwargs={"pk": user.pk})
    )

    assert response.status_code == 200
    assert isinstance(response.context["form"], PasswordChangeForm)


@pytest.mark.django_db
def test_password_change_view_post_success(client, user):
    old_password = "oldpass123"

    user.set_password(old_password)
    user.save()

    client.force_login(user)

    response = client.post(
        reverse("users:password_change", kwargs={"pk": user.pk}),
        {
            "old_password": old_password,
            "new_password1": "NewStrongPass123!",
            "new_password2": "NewStrongPass123!",
        },
    )

    user.refresh_from_db()

    assert response.status_code == 302
    assert response.url == reverse("users:password_success")

    assert user.check_password("NewStrongPass123!")


@pytest.mark.django_db
def test_password_change_view_invalid_old_password(client, user):
    user.set_password("oldpass123")
    user.save()

    client.force_login(user)

    response = client.post(
        reverse("users:password_change", kwargs={"pk": user.pk}),
        {
            "old_password": "wrong-password",
            "new_password1": "NewStrongPass123!",
            "new_password2": "NewStrongPass123!",
        },
    )

    assert response.status_code == 200
    assert response.context["form"].errors


@pytest.mark.django_db
def test_password_change_view_passwords_do_not_match(client, user):
    user.set_password("oldpass123")
    user.save()

    client.force_login(user)

    response = client.post(
        reverse("users:password_change", kwargs={"pk": user.pk}),
        {
            "old_password": "oldpass123",
            "new_password1": "NewStrongPass123!",
            "new_password2": "DifferentPass123!",
        },
    )

    assert response.status_code == 200
    assert response.context["form"].errors


@pytest.mark.django_db
def test_password_change_view_adds_success_message(client, user):
    user.set_password("oldpass123")
    user.save()

    client.force_login(user)

    response = client.post(
        reverse("users:password_change", kwargs={"pk": user.pk}),
        {
            "old_password": "oldpass123",
            "new_password1": "NewStrongPass123!",
            "new_password2": "NewStrongPass123!",
        },
        follow=True,
    )

    messages = list(get_messages(response.wsgi_request))

    assert any(
        "Password changed successfully." in str(msg)
        for msg in messages
    )
