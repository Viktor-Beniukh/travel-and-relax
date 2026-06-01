import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_toggle_comment_as_approved_view(
    client,
    admin_user,
    post,
    other_user,
    post_comment_factory
):
    comment = post_comment_factory(post=post, other_user=other_user)

    comment.is_approved = False
    comment.save()

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:comment_toggle",
            kwargs={
                "comment_id": comment.id,
                "field": "is_approved",
            },
        )
    )

    comment.refresh_from_db()

    assert response.status_code == 200
    assert comment.is_approved is True


@pytest.mark.django_db
def test_toggle_comment_as_published_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:comment_toggle",
            kwargs={
                "comment_id": 999999,
                "field": "is_approved",
            },
        )
    )

    assert response.status_code == 404
