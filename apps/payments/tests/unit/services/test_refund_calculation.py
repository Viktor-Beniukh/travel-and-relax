from datetime import datetime
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.booking.models import Booking
from apps.payments.models import Payment
from apps.payments.services.refunds.calculation import RefundCalculationService


def dt(y, m, d):
    return timezone.make_aware(datetime(y, m, d))


def test_booking_without_payment_raises_error(booking):
    booking.payment_status = booking.PaymentStatus.PENDING

    with pytest.raises(ValueError, match="Booking has no payments"):
        RefundCalculationService.calculate(booking)


def test_completed_booking_raises_error(booking):
    booking.status = booking.Status.COMPLETED

    with pytest.raises(ValueError):
        RefundCalculationService.calculate(booking)


def test_not_cancelled_booking_raises_error(booking):
    booking.status = booking.Status.ACTIVE

    with pytest.raises(ValueError):
        RefundCalculationService.calculate(booking)


def test_missing_cancelled_at_raises_error(booking):
    booking.status = booking.Status.CANCELLED
    booking.cancelled_at = None

    with pytest.raises(ValueError):
        RefundCalculationService.calculate(booking)


def test_early_cancellation_full_refund(booking, payment_factory):

    booking.status = booking.Status.CANCELLED
    booking.payment_status = Booking.PaymentStatus.PAID
    booking.cancelled_at = dt(2026, 5, 1)
    booking.save()

    payment_factory(
        booking=booking,
        status=Payment.PaymentStatus.SUCCEEDED,
        amount=100
    )

    booking.refresh_from_db()

    result = RefundCalculationService.calculate(booking)

    assert result.refund_amount == 100


def test_late_cancellation_partial_refund(booking, payment_factory):

    booking.status = booking.Status.CANCELLED
    booking.payment_status = Booking.PaymentStatus.PAID
    booking.cancelled_at = dt(2026, 5, 18)
    booking.price_per_night_snapshot = 30
    booking.save()

    payment_factory(
        booking=booking,
        status=Payment.PaymentStatus.SUCCEEDED,
        amount=100
    )

    result = RefundCalculationService.calculate(booking)

    assert result.non_refundable_amount == 30
    assert result.refund_amount == 70


def test_force_majeure_half_refund(booking, payment_factory):

    booking.status = booking.Status.CANCELLED
    booking.payment_status = Booking.PaymentStatus.PAID

    booking.check_in = dt(2026, 1, 10)
    booking.check_out = dt(2026, 1, 15)
    booking.cancelled_at = dt(2026, 1, 12)

    booking.total_price = Decimal("500")
    booking.price_per_night_snapshot = Decimal("100")
    booking.save()

    payment_factory(
        booking=booking,
        status=Payment.PaymentStatus.SUCCEEDED,
        amount=500
    )

    result = RefundCalculationService.calculate(booking)

    assert result.refund_amount > 0
