from decimal import Decimal
from django.db.models import Q

from apps.pricing.models import RoomDiscount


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
        """
        self.apply_seasonal()
        self.apply_discounts()
        self.apply_final_rules()
        return self.price

    def apply_seasonal(self):
        if not self.check_date:
            return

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
            self.price *= seasonal.price_multiplier

    def apply_discounts(self):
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

        best_discount = Decimal("0.00")

        discounts = list(discounts)

        for discount in discounts:
            if discount.discount_type == RoomDiscount.DiscountType.PERCENT:
                value = self.price * discount.value / Decimal("100")
            else:
                value = min(discount.value, self.price)

            best_discount = max(best_discount, value)

        self.price -= best_discount

    def apply_final_rules(self):
        # safety floor
        if self.price < 0:
            self.price = Decimal("0.00")

        self.price = self.price.quantize(Decimal("0.01"))

        # optional: min price rule (future)
        # if self.price < self.room.min_price:
        #     self.price = self.room.min_price
