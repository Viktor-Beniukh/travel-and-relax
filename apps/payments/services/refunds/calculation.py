from decimal import Decimal

from apps.booking.models import Booking
from apps.payments.models import Payment, Refund

from apps.payments.services.refunds.schemas import RefundCalculationResult


class RefundCalculationService:

    EARLY_CANCELLATION_DAYS = 10

    @classmethod
    def calculate(cls, booking: Booking) -> RefundCalculationResult:
        if booking.payment_status == Booking.PaymentStatus.PENDING:
            raise ValueError("Booking has no payments")

        if booking.status == Booking.Status.COMPLETED:
            raise ValueError("Completed booking cannot be refunded")

        if booking.status != Booking.Status.CANCELLED:
            raise ValueError("Refund only for cancelled bookings")

        if not booking.cancelled_at:
            raise ValueError("Booking is not cancelled properly")

        cancellation_date = booking.cancelled_at.date()

        days_before_checkin = (booking.check_in - cancellation_date).days

        is_during_stay = (
            booking.check_in <= cancellation_date < booking.check_out
        )

        if is_during_stay:
            return cls._calculate_force_majeure(booking=booking)

        if days_before_checkin >= cls.EARLY_CANCELLATION_DAYS:
            return cls._calculate_early_cancellation(booking=booking)

        return cls._calculate_late_cancellation(booking=booking)

    @staticmethod
    def _calculate_early_cancellation(booking: Booking) -> RefundCalculationResult:
        payments = list(
            booking.payments.filter(
                status=Payment.PaymentStatus.SUCCEEDED
            )
        )

        refund_amount = sum(
            payment.amount for payment in payments
        )

        return RefundCalculationResult(
            refund_amount=refund_amount,
            non_refundable_amount=Decimal("0.00"),
            reason=Refund.Reason.EARLY_CANCELLATION,
            payments=payments,
            metadata={
                "policy": "early_cancellation",
                "refund_type": "full",
                "payments_count": len(payments),
            }
        )

    @classmethod
    def _calculate_late_cancellation(
            cls, booking: Booking
    ) -> RefundCalculationResult:

        first_night_price = booking.price_per_night_snapshot

        payments = list(
            booking.payments.filter(
                status=Payment.PaymentStatus.SUCCEEDED
            )
        )

        total_paid = sum(
            payment.amount for payment in payments
        )

        refund_amount = max(
            Decimal("0.00"), total_paid - first_night_price
        )

        return RefundCalculationResult(
            refund_amount=refund_amount,
            non_refundable_amount=first_night_price,
            reason=Refund.Reason.LATE_CANCELLATION,
            payments=payments,
            metadata={
                "policy": "late_cancellation",
                "first_night_price": str(first_night_price),
                "total_paid": str(total_paid),
            }
        )

    @staticmethod
    def _get_refundable_base_amount(booking: Booking) -> Decimal:

        successful_payments = booking.payments.filter(
            status=Payment.PaymentStatus.SUCCEEDED
        )

        partial_payment_exists = successful_payments.filter(
            payment_type=Payment.PaymentType.PARTIAL
        ).exists()

        # partial + remaining flow
        if partial_payment_exists:
            return sum(
                payment.amount for payment in successful_payments
                if payment.payment_type != Payment.PaymentType.PARTIAL
            )

        # full payment in one payment
        return (
                booking.total_price -
                booking.price_per_night_snapshot
        )

    @classmethod
    def _calculate_unused_amount(cls, booking) -> Decimal:

        total_nights = booking.nights
        if total_nights <= 1:
            return Decimal("0.00")

        used_nights = (
                booking.cancelled_at.date() - booking.check_in
        ).days

        used_nights = max(0, used_nights)
        used_nights = min(total_nights, used_nights)

        refundable_nights = total_nights - 1

        refundable_amount = (
            cls._get_refundable_base_amount(booking=booking)
        )

        used_refundable_nights = max(
            0, used_nights - 1
        )

        unused_refundable_nights = (
            refundable_nights - used_refundable_nights
        )

        if unused_refundable_nights <= 0:
            return Decimal("0.00")

        unused_amount = (
            refundable_amount *
            Decimal(unused_refundable_nights)
        ) / Decimal(refundable_nights)

        return unused_amount

    @classmethod
    def _calculate_force_majeure(
            cls, booking: Booking
    ) -> RefundCalculationResult:

        unused_amount = cls._calculate_unused_amount(booking=booking)

        refund_amount = unused_amount / Decimal("2")

        payments = list(
            booking.payments.filter(
                status=Payment.PaymentStatus.SUCCEEDED
            )
        )

        return RefundCalculationResult(
            refund_amount=refund_amount,
            non_refundable_amount=(
                    booking.total_price - refund_amount
            ),
            reason=Refund.Reason.FORCE_MAJEURE,
            payments=payments,
            metadata={
                "policy": "force_majeure",
                "unused_amount": str(unused_amount),
                "refund_amount": str(refund_amount),
            }
        )
