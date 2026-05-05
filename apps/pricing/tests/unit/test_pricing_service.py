from datetime import date, timedelta
from decimal import Decimal

import pytest

from apps.pricing.services.pricing_service import PricingService


@pytest.mark.django_db
def test_price_applies_seasonal_before_discount(room, seasonal_price, discount_percent):
    seasonal_price.price_multiplier = Decimal("2.00")
    seasonal_price.save()

    discount_percent.value = Decimal("10.00")
    discount_percent.save()

    service = PricingService(
        room=room,
        check_date=seasonal_price.date_from,
    )

    result = service.calculate()

    assert result.total == Decimal("180.00")


@pytest.mark.django_db
def test_best_discount_is_applied(room, discount_percent, discount_fixed):
    discount_percent.value = Decimal("10.00")
    discount_percent.save()

    discount_fixed.value = Decimal("30.00")
    discount_fixed.save()

    service = PricingService(room=room)

    result = service.calculate()

    assert result.total == Decimal("70.00")


@pytest.mark.django_db
def test_fixed_discount_cannot_exceed_price(room, discount_fixed):
    discount_fixed.value = Decimal("500.00")
    discount_fixed.save()

    service = PricingService(room=room)

    result = service.calculate()

    assert result.total == Decimal("0.00")


@pytest.mark.django_db
def test_highest_seasonal_multiplier_is_used(room, seasonal_price_factory):
    seasonal_price_factory(price_multiplier=Decimal("1.5"))
    seasonal_price_factory(price_multiplier=Decimal("2.0"))

    service = PricingService(room=room, check_date=date.today())

    result = service.calculate()

    assert result.total == Decimal("200.00")


@pytest.mark.django_db
def test_discount_out_of_date_not_applied(room, discount_percent):
    discount_percent.date_from = date.today() + timedelta(days=10)
    discount_percent.save()

    service = PricingService(room=room, check_date=date.today())

    result = service.calculate()

    assert result.total == Decimal("100.00")


@pytest.mark.django_db
def test_price_is_rounded(room, discount_percent):
    room.price_per_night = Decimal("99.999")
    discount_percent.value = Decimal("0.00")
    discount_percent.save()

    result = PricingService(room=room).calculate()

    assert result.total == Decimal("100.00")
