import pytest

from decimal import Decimal

from apps.booking.models import Booking
from apps.booking.services.payment_sync import BookingPaymentSyncService
from apps.payments.models import Payment


@pytest.mark.django_db
def test_sync_no_payments(booking):
    result = BookingPaymentSyncService.sync(booking)

    booking.refresh_from_db()

    assert booking.payment_status == Booking.PaymentStatus.PENDING
    assert booking.paid_amount == Decimal("0.00")
    assert booking.remaining_amount == booking.total_price
    assert result["status_changed"] is False


def test_sync_full_payment(booking, payment_factory):
    payment_factory(booking, Decimal("300.00"), Payment.PaymentStatus.SUCCEEDED)

    BookingPaymentSyncService.sync(booking)

    booking.refresh_from_db()

    assert booking.payment_status == Booking.PaymentStatus.PAID
    assert booking.status == Booking.Status.CONFIRMED
    assert booking.remaining_amount == Decimal("0.00")


def test_sync_partial_payment(booking, payment_factory):
    payment_factory(booking, Decimal("100.00"), Payment.PaymentStatus.SUCCEEDED)

    BookingPaymentSyncService.sync(booking)

    booking.refresh_from_db()

    assert booking.payment_status == Booking.PaymentStatus.PARTIALLY_PAID
    assert booking.status == Booking.Status.CONFIRMED


def test_paid_until_full(booking, payment_factory):
    payment_factory(booking, booking.total_price, Payment.PaymentStatus.SUCCEEDED)

    BookingPaymentSyncService.sync(booking)

    booking.refresh_from_db()

    assert booking.paid_until == booking.check_out


def test_paid_until_partial(booking, payment_factory):
    payment_factory(booking, Decimal("200.00"), Payment.PaymentStatus.SUCCEEDED)

    BookingPaymentSyncService.sync(booking)

    booking.refresh_from_db()

    assert booking.paid_until is not None
    assert booking.paid_until > booking.check_in


def test_overpayment_capped(booking, payment_factory):
    payment_factory(booking, Decimal("9999.00"), Payment.PaymentStatus.SUCCEEDED)

    BookingPaymentSyncService.sync(booking)

    booking.refresh_from_db()

    assert booking.remaining_amount == Decimal("0.00")


def test_status_changed_flag(booking, payment_factory):
    payment_factory(booking, Decimal("100.00"), Payment.PaymentStatus.SUCCEEDED)

    result = BookingPaymentSyncService.sync(booking)

    assert "status_changed" in result
