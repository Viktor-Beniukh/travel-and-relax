import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_all_posts_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:post_list")
    )

    assert response.status_code == 200

    assert response.context["title"] == (
        "Travel & Relax - Posts"
    )

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/pages/all_posts.html"
        in templates
    )


@pytest.mark.django_db
def test_all_posts_block_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:post_block")
    )

    assert response.status_code == 200

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/includes/blog/post_block.html"
        in templates
    )


@pytest.mark.django_db
def test_post_detail_success(client, admin_user, post):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:post_detail",
            kwargs={"post_id": post.id}
        )
    )

    assert response.status_code == 200

    assert "post" in response.context

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/partials/blog/post_detail_modal.html"
        in templates
    )


@pytest.mark.django_db
def test_post_detail_not_found(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:post_detail",
            kwargs={"post_id": 999999}
        )
    )

    assert response.status_code == 404
