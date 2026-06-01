import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_discount_priority_display_edit_form_view(
    client,
    admin_user,
    discount_percent,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:discount_priority_edit_form",
            kwargs={"discount_id": discount_percent.id},
        )
    )

    assert response.status_code == 200
    assert response.context["discount"] == discount_percent


@pytest.mark.django_db
def test_discount_priority_update_view_success(
    client,
    admin_user,
    discount_percent,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:discount_priority_update",
            kwargs={"discount_id": discount_percent.id},
        ),
        {"priority": 1},
    )

    assert response.status_code == 200

    discount_percent.refresh_from_db()

    assert discount_percent.priority == 1


@pytest.mark.django_db
def test_discount_priority_update_view_empty_value(
    client,
    admin_user,
    discount_percent,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:discount_priority_update",
            kwargs={"discount_id": discount_percent.id},
        ),
        {"priority": ""},
    )

    assert response.status_code == 200
    assert response.context["error"] == "Value is required"
    assert response.context["submitted_value"] == ""


@pytest.mark.django_db
def test_discount_priority_update_view_negative_value(
    client,
    admin_user,
    discount_percent,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:discount_priority_update",
            kwargs={"discount_id": discount_percent.id},
        ),
        {"priority": -1},
    )

    assert response.status_code == 200

    discount_percent.refresh_from_db()
    assert discount_percent.priority != -1

    assert response.context["error"] == "Priority must be zero or greater"


@pytest.mark.django_db
def test_discount_priority_update_view_invalid_format(
    client,
    admin_user,
    discount_percent,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:discount_priority_update",
            kwargs={"discount_id": discount_percent.id},
        ),
        {"priority": "abc"},
    )

    assert response.status_code == 200

    discount_percent.refresh_from_db()

    assert response.context["error"] == "Invalid priority. Please enter a valid number."
