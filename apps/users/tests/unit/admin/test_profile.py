import pytest

from apps.users.admin import ProfileAdmin
from apps.users.models import Profile


@pytest.mark.django_db
def test_profile_admin_image_show_returns_img_tag(user):
    profile = user.profile

    profile.image = "test.jpg"

    admin = ProfileAdmin(Profile, None)

    result = admin.image_show(profile)

    assert "<img" in result
    assert "width='30'" in result


@pytest.mark.django_db
def test_profile_admin_image_show_returns_none(user):
    profile = user.profile

    admin = ProfileAdmin(Profile, None)

    result = admin.image_show(profile)

    assert result == "None"
