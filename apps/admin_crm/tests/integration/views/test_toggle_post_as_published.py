import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_toggle_post_as_published_view(
    client,
    admin_user,
    post,
):

    post.is_published = False
    post.save()

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:post_toggle",
            kwargs={
                "post_id": post.id,
                "field": "is_published",
            },
        )
    )

    post.refresh_from_db()

    assert response.status_code == 200
    assert post.is_published is True


@pytest.mark.django_db
def test_toggle_post_as_published_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:post_toggle",
            kwargs={
                "post_id": 999999,
                "field": "is_published",
            },
        )
    )

    assert response.status_code == 404
