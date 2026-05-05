from decimal import Decimal
from django.db.models import Q

from apps.pricing.models import RoomDiscount
from apps.pricing.services.breakdown_price import PriceBreakdown


class PricingService:
    def __init__(self, room, check_date=None, seasonal_prices=None, discounts=None):
        self.room = room
        self.check_date = check_date
        self.price = room.price_per_night
        self._seasonal_prices = seasonal_prices
        self._discounts = discounts

    def calculate(self):
        """
        Pricing rules order (IMPORTANT):

        1. Apply seasonal multiplier first
        2. Apply discounts on top of seasonal price

        This means discounts are calculated from the adjusted (seasonal) price,
        not from the base room price.

        ⚠️ Do not change order without business approval.

        Returns full pricing breakdown
        """

        base_price = self.room.price_per_night

        price = base_price

        price, multiplier = self._apply_seasonal(price)

        price, discount = self._apply_discounts(price)

        price = self._apply_final_rules(price)

        return PriceBreakdown(
            base=base_price,
            multiplier=multiplier,
            discount=discount,
            total=price,
        )

    def _apply_seasonal(self, price):
        multiplier = Decimal("1.00")

        if not self.check_date:
            return price, multiplier

        seasonal = (
            self._seasonal_prices
            if self._seasonal_prices is not None
            else self.room.seasonal_prices.all()
        )

        seasonal = (
            seasonal.filter(
                date_from__lte=self.check_date,
                date_to__gte=self.check_date
            )
            .order_by("-price_multiplier")
            .first()
        )

        if seasonal:
            multiplier = seasonal.price_multiplier
            price = price * multiplier

        return price, multiplier

    def _apply_discounts(self, price):
        best_discount = Decimal("0.00")

        discounts = (
            self._discounts
            if self._discounts is not None
            else self.room.discounts.filter(is_active=True)
        )

        if self.check_date:
            discounts = discounts.filter(
                Q(date_from__lte=self.check_date) | Q(date_from__isnull=True),
                Q(date_to__gte=self.check_date) | Q(date_to__isnull=True),
            )

        for discount in discounts:
            if discount.discount_type == RoomDiscount.DiscountType.PERCENT:
                value = price * discount.value / Decimal("100")
            else:
                value = min(discount.value, price)

            best_discount = max(best_discount, value)

        return price - best_discount, best_discount

    def _apply_final_rules(self, price):
        if price < 0:
            price = Decimal("0.00")

        return price.quantize(Decimal("0.01"))
