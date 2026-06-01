import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_all_comments_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:comment_list")
    )

    assert response.status_code == 200

    assert response.context["title"] == (
        "Travel & Relax - Comments"
    )

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/pages/all_comments.html"
        in templates
    )


@pytest.mark.django_db
def test_all_comments_block_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:comment_block")
    )

    assert response.status_code == 200

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/includes/blog/comment_block.html"
        in templates
    )


@pytest.mark.django_db
def test_comment_detail_success(
    client,
    admin_user,
    post_comment_factory,
    post,
    other_user
):
    comment = post_comment_factory(post=post, other_user=other_user)

    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:comment_detail",
            kwargs={"comment_id": comment.id}
        )
    )

    assert response.status_code == 200

    assert "comment" in response.context

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/partials/blog/comment_detail_modal.html"
        in templates
    )


@pytest.mark.django_db
def test_comment_detail_not_found(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:comment_detail",
            kwargs={"comment_id": 999999}
        )
    )

    assert response.status_code == 404
