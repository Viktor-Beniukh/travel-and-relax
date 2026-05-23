import pytest

from datetime import date
from decimal import Decimal
from types import SimpleNamespace

from apps.booking.services.price_calendar import (
    get_price_calendar,
)


@pytest.mark.django_db
class TestGetPriceCalendar:

    def test_return_calendar_for_specified_days(
        self,
        room,
        monkeypatch,
    ):
        def mock_calculate(self):
            return SimpleNamespace(
                total=Decimal("100.00"),
                multiplier=Decimal("1.00"),
                discount=Decimal("0.00"),
            )

        monkeypatch.setattr(
            "apps.booking.services.price_calendar.PricingService.calculate",
            mock_calculate,
        )

        start_date = date(2026, 5, 23)

        result = get_price_calendar(
            room=room,
            start_date=start_date,
            days=3,
        )

        assert len(result) == 3

        assert result[0]["date"] == date(2026, 5, 23)
        assert result[1]["date"] == date(2026, 5, 24)
        assert result[2]["date"] == date(2026, 5, 25)

    def test_return_pricing_data(
        self,
        room,
        monkeypatch,
    ):
        def mock_calculate(self):
            return SimpleNamespace(
                total=Decimal("150.00"),
                multiplier=Decimal("1.20"),
                discount=Decimal("10.00"),
            )

        monkeypatch.setattr(
            "apps.booking.services.price_calendar.PricingService.calculate",
            mock_calculate,
        )

        result = get_price_calendar(
            room=room,
            start_date=date(2026, 5, 23),
            days=1,
        )

        day = result[0]

        assert day["price"] == Decimal("150.00")
        assert day["multiplier"] == Decimal("1.20")
        assert day["discount"] == Decimal("10.00")

    def test_mark_booked_dates(
        self,
        room,
        monkeypatch,
    ):
        def mock_calculate(self):
            return SimpleNamespace(
                total=Decimal("100.00"),
                multiplier=Decimal("1.00"),
                discount=Decimal("0.00"),
            )

        monkeypatch.setattr(
            "apps.booking.services.price_calendar.PricingService.calculate",
            mock_calculate,
        )

        booked_ranges = [
            {
                "check_in": date(2026, 5, 24),
                "check_out": date(2026, 5, 26),
            }
        ]

        result = get_price_calendar(
            room=room,
            start_date=date(2026, 5, 23),
            days=4,
            booked_ranges=booked_ranges,
        )

        assert result[0]["is_booked"] is False
        assert result[1]["is_booked"] is True
        assert result[2]["is_booked"] is True
        assert result[3]["is_booked"] is False

    def test_return_not_booked_when_no_ranges(
        self,
        room,
        monkeypatch,
    ):
        def mock_calculate(self):
            return SimpleNamespace(
                total=Decimal("100.00"),
                multiplier=Decimal("1.00"),
                discount=Decimal("0.00"),
            )

        monkeypatch.setattr(
            "apps.booking.services.price_calendar.PricingService.calculate",
            mock_calculate,
        )

        result = get_price_calendar(
            room=room,
            start_date=date(2026, 5, 23),
            days=2,
        )

        assert result[0]["is_booked"] is False
        assert result[1]["is_booked"] is False
