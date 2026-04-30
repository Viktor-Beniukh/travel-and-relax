from datetime import timedelta
from decimal import Decimal

from apps.pricing.services.pricing_service import PricingService


def calculate_booking_total_price(room, check_in, check_out):
    if not check_in or not check_out or check_in >= check_out:
        return Decimal("0.00")

    total = Decimal("0.00")
    current_date = check_in

    while current_date < check_out:
        daily_price = PricingService(
            room=room,
            check_date=current_date
        ).calculate()

        total += daily_price
        current_date += timedelta(days=1)

    return total
