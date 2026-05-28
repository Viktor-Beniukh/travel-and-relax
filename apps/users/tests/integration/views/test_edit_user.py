import pytest

from django.urls import reverse

from apps.users.forms import UserUpdateForm
from apps.users.models import Profile


@pytest.mark.django_db
def test_edit_user_view_requires_login(client):
    response = client.get(reverse("users:edit_user"))

    assert response.status_code == 302
    assert reverse("users:login") in response.url


@pytest.mark.django_db
def test_edit_user_view_get(client, user):
    client.force_login(user)

    response = client.get(reverse("users:edit_user"))

    assert response.status_code == 200
    assert "form" in response.context
    assert isinstance(response.context["form"], UserUpdateForm)


@pytest.mark.django_db
def test_edit_user_view_post_success(client, user):
    client.force_login(user)

    response = client.post(
        reverse("users:edit_user"),
        {
            "first_name": "John",
            "last_name": "Doe",
            "phone_number": "+380501234567"
        },
    )

    user.refresh_from_db()

    assert response.status_code == 200
    assert user.first_name == "John"
    assert user.last_name == "Doe"
    assert user.phone_number == "+380501234567"


@pytest.mark.django_db
def test_edit_user_view_post_renders_profile_partial(client, user):
    client.force_login(user)

    response = client.post(
        reverse("users:edit_user"),
        {
            "first_name": "John",
            "last_name": "Doe",
            "phone_number": "+380501234567"
        },
    )

    assert response.status_code == 200

    templates = [t.name for t in response.templates if t.name]

    assert "apps/users/partials/profile_update_oob.html" in templates


@pytest.mark.django_db
def test_edit_user_view_post_invalid_data(client, user):
    client.force_login(user)

    response = client.post(
        reverse("users:edit_user"),
        {
            "first_name": "John",
            "last_name": "Doe",
            "phone_number": "invalid-phone",
        },
    )

    assert response.status_code == 200
    assert "form" in response.context
    assert response.context["form"].errors


@pytest.mark.django_db
def test_edit_user_view_creates_profile_if_missing(client, user):
    Profile.objects.filter(user=user).delete()

    client.force_login(user)

    response = client.get(reverse("users:edit_user"))

    assert response.status_code == 200
    assert Profile.objects.filter(user=user).exists()


@pytest.mark.django_db
def test_edit_user_view_invalid_phone(client, user):
    client.force_login(user)

    response = client.post(
        reverse("users:edit_user"),
        {
            "first_name": "John",
            "last_name": "Doe",
            "phone_number": "12345",
        },
    )

    user.refresh_from_db()

    assert response.status_code == 200
    assert "phone_number" in response.context["form"].errors
    assert user.first_name == ""
