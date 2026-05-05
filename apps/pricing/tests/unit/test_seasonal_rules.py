import pytest

from datetime import date
from decimal import Decimal

from apps.pricing.services.pricing_service import PricingService
from apps.pricing.tests.assert_helper import assert_breakdown


@pytest.mark.django_db
def test_highest_seasonal_multiplier_is_used(room, seasonal_price_factory):
    seasonal_price_factory(price_multiplier=Decimal("1.5"))
    seasonal_price_factory(price_multiplier=Decimal("2.0"))

    service = PricingService(room=room, check_date=date.today())

    result = service.calculate()

    assert_breakdown(
        result,
        multiplier=Decimal("2.0"),
    )


@pytest.mark.django_db
def test_default_multiplier_is_one(room):
    service = PricingService(room=room)

    result = service.calculate()

    assert_breakdown(
        result,
        multiplier=Decimal("1.00"),
    )
