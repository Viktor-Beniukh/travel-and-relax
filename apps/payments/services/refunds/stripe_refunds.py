import stripe

from decimal import Decimal

from django.conf import settings
from django.db import transaction

from apps.booking.models import Booking
from apps.payments.models import Refund, RefundGroup
from apps.payments.services.refunds.calculation import RefundCalculationService

stripe.api_key = settings.STRIPE_SECRET_KEY


class RefundExecutionService:

    @classmethod
    @transaction.atomic
    def execute(cls, booking: Booking):

        booking = Booking.objects.select_for_update().get(id=booking.id)

        # 1. IDEMPOTENCY CHECK (strict)
        refund_group = getattr(booking, "refund_group", None)

        if refund_group and refund_group.status in [
            RefundGroup.Status.PROCESSING,
            RefundGroup.Status.SUCCEEDED
        ]:
            return list(refund_group.refunds.all())

        # 2. CALCULATION
        calculation = RefundCalculationService.calculate(booking=booking)

        # 3. CREATE GROUP
        refund_group = RefundGroup.objects.create(
            booking=booking,
            reason=calculation.reason,
            refund_amount=calculation.refund_amount,
            status=RefundGroup.Status.PROCESSING,
        )

        remaining_amount = calculation.refund_amount
        refunds = []

        payments = sorted(
            calculation.payments,
            key=lambda p: (p.payment_type, p.created_at),
            reverse=True
        )

        # 4. DISTRIBUTE REFUND
        for payment in payments:

            if remaining_amount <= Decimal("0.00"):
                break

            amount = min(payment.amount, remaining_amount)

            refund = Refund.objects.create(
                refund_group=refund_group,
                booking=booking,
                payment=payment,
                amount=amount,
                reason=calculation.reason,
                status=Refund.Status.PROCESSING,
                metadata=calculation.metadata,
            )

            try:
                stripe_refund = stripe.Refund.create(
                    payment_intent=payment.stripe_payment_intent_id,
                    amount=int(amount * 100),
                )

                refund.status = Refund.Status.PROCESSING
                refund.stripe_refund_id = stripe_refund.id

                refund.save(update_fields=[
                    "status",
                    "stripe_refund_id",
                    "updated_at",
                ])

            except stripe.error.StripeError as exc:

                refund.status = Refund.Status.FAILED
                refund.failed_reason = str(exc)
                refund.save(update_fields=[
                    "status",
                    "failed_reason",
                    "updated_at",
                ])

                refund_group.status = RefundGroup.Status.FAILED
                refund_group.save(update_fields=["status", "updated_at"])

                raise

            remaining_amount -= amount
            refunds.append(refund)

        # 5. FINALIZE GROUP
        has_failed = any(r.status == Refund.Status.FAILED for r in refunds)

        refund_group.status = (
            RefundGroup.Status.FAILED
            if has_failed
            else RefundGroup.Status.SUCCEEDED
        )

        refund_group.save(update_fields=["status", "updated_at"])

        # 6. UPDATE BOOKING
        cls._update_booking_payment_status(booking)

        return refunds

    @staticmethod
    def _update_booking_payment_status(booking: Booking):

        refund_group = getattr(booking, "refund_group", None)

        if not refund_group:
            return

        if refund_group.status == RefundGroup.Status.SUCCEEDED:
            booking.payment_status = Booking.PaymentStatus.REFUNDED
            booking.save(update_fields=["payment_status", "updated_at"])
