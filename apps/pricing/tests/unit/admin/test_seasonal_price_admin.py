import pytest

from unittest.mock import Mock

from apps.pricing.admin import SeasonalPriceAdmin
from apps.pricing.models import SeasonalPrice


@pytest.mark.django_db
def test_multiplier_display(
    rf, seasonal_price, admin_user
):
    admin = SeasonalPriceAdmin(
        SeasonalPrice,
        Mock()
    )

    result = admin.multiplier_display(
        seasonal_price
    )

    assert result == f"x{seasonal_price.price_multiplier}"


@pytest.mark.django_db
def test_period_display_with_dates(
    rf, seasonal_price, admin_user
):
    admin = SeasonalPriceAdmin(
        SeasonalPrice,
        Mock()
    )

    result = admin.period(seasonal_price)

    expected = (
        f"{seasonal_price.date_from:%Y-%m-%d} "
        f"→ "
        f"{seasonal_price.date_to:%Y-%m-%d}"
    )

    assert result == expected
