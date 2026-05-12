import stripe
import logging

from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.booking.models import Booking
from apps.payments.models import Refund, RefundGroup
from apps.payments.services.refunds.calculation import RefundCalculationService
from apps.payments.services.refunds.refund_group_service import update_refund_group

logger = logging.getLogger(__name__)

stripe.api_key = settings.STRIPE_SECRET_KEY


class RefundExecutionService:

    @classmethod
    @transaction.atomic
    def execute(cls, booking: Booking, created_by=None):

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
            created_by=created_by,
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

                stripe_status = stripe_refund.status

                refund.stripe_refund_id = stripe_refund.id

                if stripe_status == "succeeded":
                    refund.status = Refund.Status.SUCCEEDED
                    refund.succeeded_at = timezone.now()

                elif stripe_status == "failed":
                    refund.status = Refund.Status.FAILED
                    refund.failed_reason = stripe_refund.failure_reason or ""

                else:
                    refund.status = Refund.Status.PROCESSING

                refund.save(update_fields=[
                    "status",
                    "stripe_refund_id",
                    "succeeded_at",
                    "failed_reason",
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

            except Exception as exc:
                logger.exception(exc)
                raise

            remaining_amount -= amount
            refunds.append(refund)

        # FINAL GROUP STATE SYNC
        update_refund_group(group=refund_group)

        logger.warning(f"Creating refund for booking {booking.id}")

        return refunds
