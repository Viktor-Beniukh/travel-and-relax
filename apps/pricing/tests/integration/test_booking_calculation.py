import pytest

from datetime import date
from decimal import Decimal

from apps.pricing.services.calculate_booking_price import calculate_booking_total_price


@pytest.mark.django_db
def test_booking_total_multiple_days(room):
    check_in = date(2026, 1, 1)
    check_out = date(2026, 1, 4)

    result = calculate_booking_total_price(room, check_in, check_out)

    assert result.total == Decimal("300.00")  # 3 nights


@pytest.mark.django_db
def test_booking_total_with_seasonal_variation(room, seasonal_price):
    seasonal_price.date_from = date(2026, 1, 2)
    seasonal_price.date_to = date(2026, 1, 2)
    seasonal_price.price_multiplier = Decimal("2.00")
    seasonal_price.save()

    check_in = date(2026, 1, 1)
    check_out = date(2026, 1, 3)

    result = calculate_booking_total_price(room, check_in, check_out)

    # day 1 = 100
    # day 2 = 200
    assert result.total == Decimal("300.00")
