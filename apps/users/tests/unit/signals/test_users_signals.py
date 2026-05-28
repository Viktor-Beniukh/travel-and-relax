import pytest

from unittest.mock import patch

from django.contrib.auth import get_user_model

from apps.users.models import Profile

User = get_user_model()


@pytest.mark.django_db
def test_profile_created_by_signal():
    user = User.objects.create_user(
        email="test@test.com",
        username="testuser",
        password="123"
    )

    assert Profile.objects.filter(user=user).exists()


@pytest.mark.django_db
@patch("django.core.cache.cache.delete")
def test_cache_delete_called(mock_delete, user):
    user.save()

    mock_delete.assert_called_with("reviews_is_checked")
