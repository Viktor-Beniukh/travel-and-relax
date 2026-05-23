from types import SimpleNamespace

import pytest

from decimal import Decimal

from django.core.exceptions import ValidationError

from apps.booking.services.paid_amount_validate import BookingFullPaymentValidationService


def test_full_payment_must_be_positive(booking):
    with pytest.raises(ValidationError):
        BookingFullPaymentValidationService.validate_full_payment_amount(
            booking, Decimal("0")
        )


def test_full_payment_already_paid():
    booking = SimpleNamespace(
        remaining_amount=Decimal("0.00")
    )

    with pytest.raises(ValidationError):
        BookingFullPaymentValidationService.validate_full_payment_amount(
            booking, Decimal("100.00")
        )


def test_full_payment_must_match_remaining(booking):
    with pytest.raises(ValidationError):
        BookingFullPaymentValidationService.validate_full_payment_amount(
            booking, Decimal("250.00")
        )


def test_full_payment_valid(booking):
    BookingFullPaymentValidationService.validate_full_payment_amount(
        booking, Decimal("300.00")
    )
