import pytest

from apps.users.models import User


@pytest.mark.django_db
def test_create_user_creates_regular_user():
    user = User.objects.create_user(
        email="test@example.com",
        password="testpass123",
        username="testuser"
    )

    assert user.email == "test@example.com"
    assert user.is_staff is False
    assert user.is_superuser is False
    assert user.check_password("testpass123") is True


@pytest.mark.django_db
def test_create_user_without_email_raises_error():
    with pytest.raises(ValueError) as exc:
        User.objects.create_user(
            email=None,
            password="testpass123"
        )

    assert "email" in str(exc.value)


@pytest.mark.django_db
def test_create_superuser_sets_flags():
    user = User.objects.create_superuser(
        email="admin@example.com",
        password="adminpass123",
        username="admin"
    )

    assert user.is_staff is True
    assert user.is_superuser is True


import pytest


@pytest.mark.django_db
def test_create_superuser_invalid_staff_flag_raises():
    with pytest.raises(ValueError):
        User.objects.create_superuser(
            email="admin@example.com",
            password="adminpass123",
            is_staff=False,
            username="admin"
        )


@pytest.mark.django_db
def test_create_superuser_invalid_superuser_flag_raises():
    with pytest.raises(ValueError):
        User.objects.create_superuser(
            email="admin@example.com",
            password="adminpass123",
            is_superuser=False,
            username="admin"
        )


@pytest.mark.django_db
def test_user_str_returns_username():
    user = User.objects.create_user(
        email="test@example.com",
        password="testpass123",
        username="testuser"
    )

    assert str(user) == "testuser"


@pytest.mark.django_db
def test_user_full_name_returns_full_name():
    user = User.objects.create_user(
        email="test@example.com",
        password="testpass123",
        username="testuser",
        first_name="John",
        last_name="Doe"
    )

    assert user.full_name == "John Doe"


@pytest.mark.django_db
def test_user_full_name_fallback_to_username():
    user = User.objects.create_user(
        email="test@example.com",
        password="testpass123",
        username="testuser"
    )

    assert user.full_name == "testuser"
