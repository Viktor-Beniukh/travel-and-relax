from django.urls import reverse

from apps.booking.services.constants import CALENDAR_DAYS


def test_calendar_integration_flow(client, room):
    url = reverse("booking:booking_price_calendar", args=[room.id])

    response = client.get(url, {
        "check_in": "2026-05-10",
        "check_out": "2026-05-12",
    })

    assert response.status_code == 200

    calendar = response.context["calendar"]

    assert len(calendar) == CALENDAR_DAYS

    # checking the structure of the element
    item = calendar[0]
    assert "date" in item
    assert "price" in item
    assert "is_booked" in item
