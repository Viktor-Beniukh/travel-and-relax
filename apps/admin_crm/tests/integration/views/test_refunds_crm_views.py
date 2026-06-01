import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_all_refunds_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:refund_list")
    )

    assert response.status_code == 200

    assert response.context["title"] == (
        "Travel & Relax - Refunds"
    )
    assert "currency" in response.context

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/pages/all_refunds.html"
        in templates
    )


@pytest.mark.django_db
def test_all_refunds_block_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:refund_block")
    )

    assert response.status_code == 200

    assert "currency" in response.context

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/includes/payments/refund_block.html"
        in templates
    )
