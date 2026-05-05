from datetime import timedelta

from apps.pricing.services.pricing_service import PricingService


def get_price_calendar(room, start_date, days=30, booked_ranges=None):
    result = []

    current = start_date

    for _ in range(days):
        is_booked = False

        if booked_ranges:
            for range_ in booked_ranges:
                if range_["check_in"] <= current < range_["check_out"]:
                    is_booked = True
                    break

        breakdown = PricingService(
            room=room,
            check_date=current
        ).calculate()

        result.append({
            "date": current,
            "price": breakdown.total,
            "multiplier": breakdown.multiplier,
            "discount": breakdown.discount,
            "is_booked": is_booked,
        })

        current += timedelta(days=1)

    return result
