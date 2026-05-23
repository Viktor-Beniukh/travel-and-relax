import pytest

from django.urls import reverse


@pytest.mark.django_db
def test_booking_success_view(client, booking):
    url = reverse("booking:success", args=[booking.id])

    response = client.get(url)

    assert response.status_code == 200
    assert "apps/booking/booking_success.html" in [t.name for t in response.templates]

    assert response.context["booking"].id == booking.id
    assert response.context["title"] == "Travel & Relax - Booking Confirmed"
    assert response.context["page_name"] == "Booking Confirmed"
    assert response.context["currency"] is not None
