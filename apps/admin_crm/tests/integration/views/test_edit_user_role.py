import pytest
import json

from django.urls import reverse


@pytest.mark.django_db
def test_edit_user_role_view_get(client, admin_user, user):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:edit_role",
            kwargs={"person_id": user.id}
        )
    )

    assert response.status_code == 200
    assert "form" in response.context
    assert response.context["person"] == user

    assert "HX-Trigger" in response
    assert json.loads(response["HX-Trigger"]) == {
        "openRoleModal": True
    }


@pytest.mark.django_db
def test_edit_user_role_view_post_success(client, admin_user, user):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:edit_role",
            kwargs={"person_id": user.id}
        ),
        {
            "role": "manager",
        },
    )

    user.refresh_from_db()

    assert response.status_code == 200
    assert user.role == "manager"

    trigger = json.loads(response["HX-Trigger"])

    assert trigger == {
        "roleUpdated": {
            "person_id": user.id,
            "text": "manager",
        }
    }


@pytest.mark.django_db
def test_edit_user_role_view_clear_role(client, admin_user, user):
    user.role = "Manager"
    user.save()

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:edit_role",
            kwargs={"person_id": user.id}
        ),
        {
            "role": "",
        }
    )

    user.refresh_from_db()

    assert user.role is None

    assert json.loads(response["HX-Trigger"]) == {
        "roleUpdated": {
            "person_id": user.id,
            "text": "",
        }
    }


@pytest.mark.django_db
def test_edit_user_role_view_user_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:edit_role",
            kwargs={"person_id": 999999}
        )
    )

    assert response.status_code == 404
