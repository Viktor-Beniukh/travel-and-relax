import pytest

from django.core.exceptions import ValidationError

from apps.pricing.models import RoomDiscount


@pytest.mark.django_db
def test_discount_value_cannot_be_negative(room):
    discount = RoomDiscount(
        room=room,
        name="Summer",
        discount_type=RoomDiscount.DiscountType.FIXED,
        value=-10
    )

    with pytest.raises(ValidationError):
        discount.full_clean()


@pytest.mark.django_db
def test_percent_discount_cannot_exceed_100(room):
    discount = RoomDiscount(
        room=room,
        name="Huge Discount",
        discount_type=RoomDiscount.DiscountType.PERCENT,
        value=150
    )

    with pytest.raises(ValidationError):
        discount.full_clean()


@pytest.mark.django_db
def test_percent_discount_is_valid(room):
    discount = RoomDiscount(
        room=room,
        name="Promo",
        discount_type=RoomDiscount.DiscountType.PERCENT,
        value=25
    )

    discount.full_clean()


def test_discount_period_property(discount):
    assert (
        discount.period
        == f"{discount.date_from} → {discount.date_to}"
    )


def test_discount_str(discount):
    assert str(discount) == f"{discount.name} ({discount.room.name})"
