import pytest

from datetime import date, timedelta
from decimal import Decimal

from apps.pricing.services.pricing_service import PricingService
from apps.pricing.tests.assert_helper import assert_breakdown


@pytest.mark.django_db
def test_best_discount_is_applied(room, discount_percent, discount_fixed):
    discount_percent.value = Decimal("10.00")
    discount_percent.save()

    discount_fixed.value = Decimal("30.00")
    discount_fixed.save()

    service = PricingService(room=room)

    result = service.calculate()

    assert_breakdown(
        result,
        discount=Decimal("30.00"),
    )


@pytest.mark.django_db
def test_fixed_discount_cannot_exceed_price(room, discount_fixed):
    discount_fixed.value = Decimal("500.00")
    discount_fixed.save()

    service = PricingService(room=room)

    result = service.calculate()

    assert_breakdown(
        result,
        discount=Decimal("100.00"),
        total=Decimal("0.00"),
    )


@pytest.mark.django_db
def test_discount_out_of_date_not_applied(room, discount_percent):
    discount_percent.date_from = date.today() + timedelta(days=10)
    discount_percent.save()

    service = PricingService(room=room, check_date=date.today())

    result = service.calculate()

    assert_breakdown(
        result,
        discount=Decimal("0.00"),
    )
