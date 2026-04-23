from decimal import Decimal


def calculate_booking_total_price(room, check_in, check_out):
    base_price = room.price_per_night

    days = (check_out - check_in).days
    if days <= 0:
        return Decimal("0.00")

    # 1. Seasonal multiplier (one active season for simplicity)
    seasonal = room.seasonal_prices.filter(
        date_from__lte=check_out,
        date_to__gte=check_in
    ).order_by("-price_multiplier").first()

    multiplier = seasonal.price_multiplier if seasonal else Decimal("1.00")

    # price per day after seasonal adjustment
    daily_base_price = base_price * multiplier

    # 2. Discounts (take all active ones)
    discounts = room.discounts.filter(is_active=True)

    best_discount_value = Decimal("0.00")

    for discount in discounts:
        if discount.discount_type == "percent":
            value = daily_base_price * discount.value / Decimal("100")
        else:
            value = discount.value

        if value > best_discount_value:
            best_discount_value = value

    final_daily_price = daily_base_price - best_discount_value

    total_price = final_daily_price * days

    return max(total_price, Decimal("0.00"))
