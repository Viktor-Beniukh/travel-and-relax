import logging

from django.db import transaction
from django.utils import timezone

from apps.booking.models import Booking
from apps.payments.models import Payment, Refund, RefundGroup
from apps.booking.services.payment_sync import BookingPaymentSyncService
from apps.payments.services.normalize_stripe import normalize_stripe_object
from apps.payments.services.refunds.refund_group_service import update_refund_group
from apps.notifications.tasks.email_tasks import (
    send_booking_confirmed_email_task,
    send_refund_processed_email_task
)

logger = logging.getLogger(__name__)


def handle_checkout_completed(event):
    try:
        session = event["data"]["object"]

        payment_intent_id = session["payment_intent"]
        metadata = session["metadata"] or {}

        payment_id = metadata["payment_id"]
        if not payment_id:
            return

        # 1. LOCK + UPDATE PAYMENT
        with transaction.atomic():
            payment = Payment.objects.select_for_update().get(id=payment_id)

            payment.stripe_payment_intent_id = payment_intent_id
            payment.status = Payment.PaymentStatus.SUCCEEDED
            payment.metadata = normalize_stripe_object(metadata)
            payment.paid_at = timezone.now()
            payment.save(update_fields=[
                "stripe_payment_intent_id",
                "status",
                "metadata",
                "paid_at"
            ])

        # 2. BUSINESS LOGIC (SYNC)
        result = BookingPaymentSyncService.sync(booking=payment.booking)

        # 3. SIDE EFFECTS (TASKS)
        if (
                result["status_changed"] and
                result["new_status"] == Booking.Status.CONFIRMED
        ):
            send_booking_confirmed_email_task.delay(booking_id=payment.booking.id)

    except Exception as e:
        logger.exception(f"checkout.completed failed: {e}")
        return


def handle_payment_succeeded(event):
    try:
        intent = event["data"]["object"]
        intent_id = intent["id"]

        # 1. LOCK + UPDATE PAYMENT
        with transaction.atomic():
            payment = Payment.objects.select_for_update().filter(
                stripe_payment_intent_id=intent_id
            ).first()

            if not payment:
                return

            if payment.status != Payment.PaymentStatus.SUCCEEDED:
                payment.status = Payment.PaymentStatus.SUCCEEDED
                payment.paid_at = payment.paid_at or timezone.now()
                payment.save(update_fields=["status", "paid_at"])

        # 2. BUSINESS LOGIC (SYNC)
        BookingPaymentSyncService.sync(booking=payment.booking)

    except Exception as e:
        logger.exception(f"checkout.succeeded failed: {e}")
        return


def handle_payment_failed(event):
    try:
        intent = event["data"]["object"]
        intent_id = intent["id"]

        with transaction.atomic():
            payment = Payment.objects.select_for_update().filter(
                stripe_payment_intent_id=intent_id
            ).first()

            if not payment:
                return

            payment.status = Payment.PaymentStatus.FAILED
            payment.paid_at = None
            payment.save(update_fields=["status", "paid_at"])

    except Exception as e:
        logger.exception(f"checkout.failed failed: {e}")
        return


def handle_checkout_expired(event):
    session = event["data"]["object"]

    metadata = session["metadata"] or {}

    payment_id = metadata["payment_id"]
    if not payment_id:
        return

    with transaction.atomic():
        payment = (
            Payment.objects
            .select_for_update()
            .filter(id=payment_id)
            .first()
        )
        if not payment:
            return

        if payment.status != Payment.PaymentStatus.PENDING:
            return

        payment.status = Payment.PaymentStatus.CANCELLED
        payment.save(update_fields=["status"])


def handle_refund_updated(event):
    refund_data = event["data"]["object"]

    stripe_refund_id = refund_data["id"]
    status = refund_data["status"]

    with transaction.atomic():

        refund = (
            Refund.objects
            .select_related("refund_group")
            .select_for_update()
            .get(stripe_refund_id=stripe_refund_id)
        )

        # 🧠 IDEMPOTENCY GUARD (NEW)
        if refund.status == Refund.Status.FAILED:
            return

        if status == "succeeded":
            refund.status = Refund.Status.SUCCEEDED
            refund.succeeded_at = timezone.now()

        elif status == "failed":
            refund.status = Refund.Status.FAILED
            refund.failed_reason = refund_data.get("failure_reason", "")

        else:
            return

        refund.save(update_fields=[
            "status",
            "succeeded_at",
            "failed_reason",
            "updated_at",
        ])

        group = refund.refund_group

        group_status = update_refund_group(group=group)

        if group_status == RefundGroup.Status.SUCCEEDED:
            transaction.on_commit(
                lambda: send_refund_processed_email_task.delay(refund_group_id=group.id)
            )
