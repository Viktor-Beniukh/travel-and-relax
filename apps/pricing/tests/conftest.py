import pytest

from datetime import date, timedelta
from decimal import Decimal


from apps.pricing.models import SeasonalPrice, RoomDiscount


@pytest.fixture
def seasonal_price(db, room):
    return SeasonalPrice.objects.create(
        room=room,
        date_from=date(2026, 1, 1),
        date_to=date(2026, 12, 31),
        price_multiplier=Decimal("1.00"),
    )


@pytest.fixture
def seasonal_price_factory(db, room):
    def factory(**kwargs):
        data = {
            "room": room,
            "date_from": date(2026, 1, 1),
            "date_to": date(2026, 12, 31),
            "price_multiplier": Decimal("1.00"),
        }
        data.update(kwargs)
        return SeasonalPrice.objects.create(**data)

    return factory


# @pytest.fixture
# def discount_percent(db, room):
#     return RoomDiscount.objects.create(
#         room=room,
#         discount_type=RoomDiscount.DiscountType.PERCENT,
#         value=Decimal("0.00"),
#         is_active=True,
#     )


@pytest.fixture
def discount_fixed(db, room):
    return RoomDiscount.objects.create(
        room=room,
        discount_type=RoomDiscount.DiscountType.FIXED,
        value=Decimal("0.00"),
        is_active=True,
    )


@pytest.fixture
def discount(db, room):
    base = date(2026, 5, 1)

    return RoomDiscount.objects.create(
        room=room,
        discount_type=RoomDiscount.DiscountType.PERCENT,
        date_from=base + timedelta(days=5),
        date_to=base + timedelta(days=25),
        value=Decimal("10.00"),
        is_active=True,
    )
