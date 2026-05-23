import pytest

from decimal import Decimal

from django.core.exceptions import ValidationError

from apps.booking.services.paid_amount_validate import BookingPaymentValidationService


def test_partial_payment_must_be_positive(booking):
    with pytest.raises(ValidationError):
        BookingPaymentValidationService.validate_partial_payment_amount(
            booking, Decimal("0")
        )


def test_partial_payment_minimum_one_night(booking):
    with pytest.raises(ValidationError):
        BookingPaymentValidationService.validate_partial_payment_amount(
            booking, Decimal("50.00")
        )


def test_partial_payment_must_match_night_multiple(booking):
    with pytest.raises(ValidationError):
        BookingPaymentValidationService.validate_partial_payment_amount(
            booking, Decimal("250.50")
        )


def test_partial_payment_exceeds_remaining(booking):
    with pytest.raises(ValidationError):
        BookingPaymentValidationService.validate_partial_payment_amount(
            booking, Decimal("500.00")
        )


def test_partial_payment_valid(booking):
    BookingPaymentValidationService.validate_partial_payment_amount(
        booking, Decimal("200.00")
    )
