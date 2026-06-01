import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_all_seasonal_prices_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:seasonal_list")
    )

    assert response.status_code == 200

    assert response.context["title"] == (
        "Travel & Relax - Seasonal Prices"
    )
    assert "form" in response.context

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/pages/seasonal_price_list.html"
        in templates
    )


@pytest.mark.django_db
def test_all_seasonal_prices_block_view(client, admin_user):
    client.force_login(admin_user)

    response = client.get(
        reverse("admin_crm:seasonal_block")
    )

    assert response.status_code == 200

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/includes/pricing/seasonal/seasonal_block.html"
        in templates
    )
