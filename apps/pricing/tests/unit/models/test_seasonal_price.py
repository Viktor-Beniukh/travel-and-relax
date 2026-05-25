import pytest

from decimal import Decimal

from datetime import date

from django.core.exceptions import ValidationError

from apps.pricing.models import SeasonalPrice


@pytest.mark.django_db
def test_date_from_must_be_before_date_to(room):
    seasonal = SeasonalPrice(
        room=room,
        name="Winter",
        date_from=date(2026, 12, 10),
        date_to=date(2026, 12, 1),
        price_multiplier=Decimal("1.5")
    )

    with pytest.raises(ValidationError):
        seasonal.full_clean()


@pytest.mark.django_db
def test_seasonal_prices_cannot_overlap(room):

    SeasonalPrice.objects.create(
        room=room,
        name="Summer",
        date_from=date(2026, 6, 1),
        date_to=date(2026, 6, 30),
        price_multiplier=Decimal("1.5")
    )

    second = SeasonalPrice(
        room=room,
        name="Another Summer",
        date_from=date(2026, 6, 15),
        date_to=date(2026, 7, 10),
        price_multiplier=Decimal("1.3")
    )

    with pytest.raises(ValidationError):
        second.full_clean()


@pytest.mark.django_db
def test_non_overlapping_seasonal_prices_allowed(room):

    SeasonalPrice.objects.create(
        room=room,
        name="June",
        date_from=date(2026, 6, 1),
        date_to=date(2026, 6, 30),
        price_multiplier=Decimal("1.5")
    )

    second = SeasonalPrice(
        room=room,
        name="July",
        date_from=date(2026, 7, 1),
        date_to=date(2026, 7, 31),
        price_multiplier=Decimal("1.2")
    )

    second.full_clean()


def test_seasonal_price_str(seasonal_price):
    assert (
        str(seasonal_price)
        == f"{seasonal_price.name} ({seasonal_price.room.name})"
    )


def test_seasonal_price_period(seasonal_price):
    assert (
        seasonal_price.period
        == f"{seasonal_price.date_from} → {seasonal_price.date_to}"
    )
