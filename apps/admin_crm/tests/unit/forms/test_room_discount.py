import pytest

from datetime import date

from apps.admin_crm.forms import (
    RoomDiscountValidator,
    RoomDiscountCreateForm,
    RoomDiscountEditForm
)
from apps.pricing.models import RoomDiscount


def test_negative_value():
    errors = RoomDiscountValidator.validate(
        discount_type=RoomDiscount.DiscountType.PERCENT,
        value=-1,
        date_from=None,
        date_to=None,
    )

    assert "value" in errors


def test_percent_over_100():
    errors = RoomDiscountValidator.validate(
        discount_type=RoomDiscount.DiscountType.PERCENT,
        value=150,
        date_from=None,
        date_to=None,
    )

    assert errors["value"] == "Percent cannot exceed 100%"


def test_invalid_date_range():
    errors = RoomDiscountValidator.validate(
        discount_type=RoomDiscount.DiscountType.PERCENT,
        value=10,
        date_from=date(2025, 1, 10),
        date_to=date(2025, 1, 1),
    )

    assert "date_to" in errors


@pytest.mark.django_db
def test_room_discount_form_valid(room):
    form = RoomDiscountCreateForm(data={
        "name": "Test",
        "discount_type": RoomDiscount.DiscountType.PERCENT,
        "value": 10,
        "room": room.id,
    })

    assert form.is_valid()


def test_form_calls_validator(room):
    form = RoomDiscountCreateForm(data={
        "name": "Test",
        "discount_type": RoomDiscount.DiscountType.PERCENT,
        "value": -1,
        "room": room.id,
    })

    assert not form.is_valid()
    assert "value" in form.errors


@pytest.mark.django_db
def test_room_discount_edit_form_valid(discount_percent):
    form = RoomDiscountEditForm(data={
        "name": "Updated",
        "discount_type": RoomDiscount.DiscountType.PERCENT,
        "value": 20,
        "date_from": "2025-01-01",
        "date_to": "2025-01-10",
    }, instance=discount_percent)

    assert form.is_valid(), form.errors


@pytest.mark.django_db
def test_room_discount_edit_missing_date_to(discount_percent):
    form = RoomDiscountEditForm(data={
        "name": "Updated",
        "discount_type": RoomDiscount.DiscountType.PERCENT,
        "value": 10,
        "date_from": "2025-01-01",
    }, instance=discount_percent)

    assert not form.is_valid()
    assert "date_to" in form.errors


@pytest.mark.parametrize("value,valid", [
    (-1, False),
    (10, True),
    (150, False),
])
def test_discount_value_cases(discount_percent, value, valid):
    form = RoomDiscountEditForm(data={
        "name": "Test",
        "discount_type": RoomDiscount.DiscountType.PERCENT,
        "value": value,
        "date_from": "2025-01-01",
        "date_to": "2025-01-10",
    }, instance=discount_percent)

    assert form.is_valid() == valid
