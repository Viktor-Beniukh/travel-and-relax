def get_room_price(room, check_date=None):
    price = room.price_per_night

    # 1. seasonal
    if check_date:
        seasonal = room.seasonal_prices.filter(
            date_from__lte=check_date,
            date_to__gte=check_date
        ).first()

        if seasonal:
            price *= seasonal.price_multiplier

    # 2. discounts
    active_discounts = room.discounts.filter(is_active=True)

    best_discount = 0

    for discount in active_discounts:
        if discount.discount_type == "percent":
            value = price * discount.value / 100
        else:
            value = discount.value

        best_discount = max(best_discount, value)

    price -= best_discount

    return max(price, 0)
