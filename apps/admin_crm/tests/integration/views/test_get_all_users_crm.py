import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_all_users_crm_view_requires_login(client):
    response = client.get(reverse("admin_crm:user_list"))

    assert response.status_code == 302


@pytest.mark.django_db
def test_all_users_view_requires_admin(client, user):
    client.force_login(user)

    response = client.get(reverse("admin_crm:user_list"))

    assert response.status_code in (302, 403)


@pytest.mark.django_db
def test_all_users_view_get(client, admin_user):
    client.force_login(admin_user)

    response = client.get(reverse("admin_crm:user_list"))

    assert response.status_code == 200
    assert response.context["title"] == "Travel & Relax - All Users"


@pytest.mark.django_db
def test_all_users_view_returns_users(client, admin_user, user_factory):
    client.force_login(admin_user)

    users = [user_factory() for _ in range(5)]

    response = client.get(reverse("admin_crm:user_list"))

    persons = response.context["persons"]

    for user in users:
        assert user in persons


@pytest.mark.django_db
def test_all_users_view_pagination(client, admin_user, user_factory):
    client.force_login(admin_user)

    [user_factory() for _ in range(15)]

    response = client.get(
        reverse("admin_crm:user_list"),
        {"page": 2},
    )

    page_obj = response.context["page_obj"]

    assert response.status_code == 200
    assert page_obj.number == 2
    assert len(page_obj.object_list) == 6


@pytest.mark.django_db
def test_all_users_view_start_index(client, admin_user, user_factory):
    client.force_login(admin_user)

    [user_factory() for _ in range(15)]

    response = client.get(
        reverse("admin_crm:user_list"),
        {"page": 2},
    )

    assert response.context["start_index"] == 11
