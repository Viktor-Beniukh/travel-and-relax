from datetime import timedelta
from decimal import Decimal

from apps.pricing.services.breakdown_price import PriceBreakdown
from apps.pricing.services.pricing_service import PricingService


def calculate_booking_total_price(room, check_in, check_out):
    if not check_in or not check_out or check_in >= check_out:
        return PriceBreakdown(
            base=Decimal("0.00"),
            multiplier=Decimal("1.00"),
            discount=Decimal("0.00"),
            total=Decimal("0.00"),
        )

    total = Decimal("0.00")
    base_price = Decimal("0.00")
    total_discount = Decimal("0.00")
    multiplier = Decimal("1.00")

    current_date = check_in

    seasonals = room.seasonal_prices.all()
    discounts = room.discounts.filter(is_active=True)

    while current_date < check_out:
        breakdown = PricingService(
            room=room,
            check_date=current_date,
            seasonal_prices=seasonals,
            discounts=discounts
        ).calculate()

        base_price += breakdown.base
        total += breakdown.total
        total_discount += breakdown.discount
        multiplier = breakdown.multiplier

        current_date += timedelta(days=1)

    return PriceBreakdown(
        base=base_price,
        multiplier=multiplier,
        discount=total_discount,
        total=total,
    )
