from decimal import Decimal

from django.urls import reverse


def test_returns_empty_response_when_missing_params(client, room):
    url = reverse("booking:booking_price_preview", args=[room.id])

    response = client.get(url)

    assert response.status_code == 200
    assert response.content == b""


def test_returns_empty_response_when_partial_params(client, room):
    url = reverse("booking:booking_price_preview", args=[room.id])

    response = client.get(url, {"check_in": "2026-05-01"})

    assert response.status_code == 200
    assert response.content == b""


def test_returns_price_preview(client, room):
    url = reverse("booking:booking_price_preview", args=[room.id])

    response = client.get(url, {
        "check_in": "2026-05-01",
        "check_out": "2026-05-03",
    })

    assert response.status_code == 200


def test_price_preview_contains_correct_data(client, room):
    url = reverse("booking:booking_price_preview", args=[room.id])

    response = client.get(url, {
        "check_in": "2026-05-01",
        "check_out": "2026-05-04",
    })

    content = response.content.decode()

    assert "Stay: 3 night(s)" in content
    assert "Total price:" in content
    assert "Base:" in content
    assert "Discount:" in content


def test_price_preview_uses_calculation_service(client, room, monkeypatch):
    called = {}

    def fake_calculate(*args, **kwargs):
        class R:
            base = Decimal("100.00")
            multiplier = Decimal("1.00")
            discount = Decimal("0.00")
            total = Decimal("300.00")
        called["used"] = True
        return R()

    monkeypatch.setattr(
        "apps.booking.views.calculate_booking_total_price",
        fake_calculate
    )

    url = reverse("booking:booking_price_preview", args=[room.id])

    response = client.get(url, {
        "check_in": "2026-05-01",
        "check_out": "2026-05-04",
    })

    assert response.status_code == 200
    assert called["used"] is True
