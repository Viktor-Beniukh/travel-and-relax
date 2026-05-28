import pytest

from django.urls import reverse

from apps.users.forms import ProfileUpdateForm


@pytest.mark.django_db
def test_edit_profile_view_requires_login(client):
    response = client.get(reverse("users:edit_profile"))

    assert response.status_code == 302


@pytest.mark.django_db
def test_edit_profile_view_get(client, user):
    client.force_login(user)

    response = client.get(reverse("users:edit_profile"))

    assert response.status_code == 200
    assert "form" in response.context
    assert isinstance(response.context["form"], ProfileUpdateForm)


@pytest.mark.django_db
def test_edit_profile_view_post_success(client, user):
    client.force_login(user)

    profile = user.profile

    response = client.post(
        reverse("users:edit_profile"),
        {
            "bio": "Python developer",
            "facebook": "https://facebook.com/test",
            "github": "https://github.com/test",
        },
    )

    profile.refresh_from_db()

    assert response.status_code == 200
    assert profile.bio == "Python developer"
    assert profile.facebook == "https://facebook.com/test"
    assert profile.github == "https://github.com/test"


@pytest.mark.django_db
def test_edit_profile_view_post_renders_oob_template(
    client, user
):
    client.force_login(user)

    response = client.post(
        reverse("users:edit_profile"),
        {
            "bio": "Updated bio",
        },
    )

    templates = [t.name for t in response.templates if t.name]

    assert "apps/users/partials/profile_update_oob.html" in templates
