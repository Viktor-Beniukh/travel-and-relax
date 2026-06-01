import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_all_payments_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:payment_list")
    )

    assert response.status_code == 200

    assert response.context["title"] == (
        "Travel & Relax - Payments"
    )
    assert "currency" in response.context

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/pages/all_payments.html"
        in templates
    )


@pytest.mark.django_db
def test_all_payments_block_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:payment_block")
    )

    assert response.status_code == 200

    assert "currency" in response.context

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/includes/payments/payment_block.html"
        in templates
    )
