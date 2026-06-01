import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_all_discounts_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:discount_list")
    )

    assert response.status_code == 200

    assert response.context["title"] == (
        "Travel & Relax - Discounts"
    )
    assert "form" in response.context

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/pages/discount_list.html"
        in templates
    )


@pytest.mark.django_db
def test_all_discounts_block_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:discount_block")
    )

    assert response.status_code == 200

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/includes/pricing/discounts/discount_block.html"
        in templates
    )
