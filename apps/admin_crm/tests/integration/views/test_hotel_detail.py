import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_hotel_detail_view(client, admin_user, hotel):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:hotel_detail",
            kwargs={"hotel_id": hotel.id}
        )
    )

    assert response.status_code == 200

    assert response.context["title"] == (
        f"Travel & Relax - {hotel.name}"
    )
    assert response.context["hotel"] == hotel

    assert "hotel_form" in response.context
    assert "image_form" in response.context

    templates = [t.name for t in response.templates]

    assert (
        "apps/admin_crm/pages/hotel_detail.html"
        in templates
    )
