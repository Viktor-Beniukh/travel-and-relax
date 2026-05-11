import logging

from django.db import transaction
from django.utils import timezone

from apps.payments.models import Payment, Refund, RefundGroup
from apps.booking.services.payment_sync import BookingPaymentSyncService
from apps.payments.services.normalize_stripe import normalize_stripe_object

logger = logging.getLogger(__name__)


def handle_checkout_completed(event):
    try:
        session = event["data"]["object"]

        payment_intent_id = session["payment_intent"]
        metadata = session["metadata"] or {}

        payment_id = metadata["payment_id"]
        if not payment_id:
            return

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
        with transaction.atomic():
            BookingPaymentSyncService.sync(booking=payment.booking)

    except Exception as e:
        logger.exception(f"checkout.completed failed: {e}")
        return


def handle_payment_succeeded(event):
    try:
        intent = event["data"]["object"]
        intent_id = intent["id"]

        payment = Payment.objects.select_for_update().filter(
            stripe_payment_intent_id=intent_id
        ).first()

        if not payment:
            return

        if payment.status != Payment.PaymentStatus.SUCCEEDED:
            payment.status = Payment.PaymentStatus.SUCCEEDED
            payment.paid_at = payment.paid_at or timezone.now()
            payment.save(update_fields=["status", "paid_at"])

        with transaction.atomic():
            BookingPaymentSyncService.sync(booking=payment.booking)

    except Exception as e:
        logger.exception(f"checkout.succeeded failed: {e}")
        return


def handle_payment_failed(event):
    try:
        intent = event["data"]["object"]
        intent_id = intent["id"]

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

    payment = Payment.objects.filter(id=payment_id).first()
    if not payment:
        return

    payment.status = Payment.PaymentStatus.CANCELLED
    payment.save(update_fields=["status"])


def handle_refund_updated(event):
    refund_data = event["data"]["object"]

    stripe_refund_id = refund_data["id"]
    status = refund_data["status"]

    refund = Refund.objects.select_related("refund_group").get(
        stripe_refund_id=stripe_refund_id
    )

    # 🧠 IDEMPOTENCY GUARD (NEW)
    if refund.status in [
        Refund.Status.SUCCEEDED,
        Refund.Status.FAILED
    ]:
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

    _update_refund_group(group=refund.refund_group)


def _update_refund_group(group):

    refunds = group.refunds.all()

    if any(r.status == Refund.Status.FAILED for r in refunds):
        group.status = RefundGroup.Status.FAILED

    elif all(r.status == Refund.Status.SUCCEEDED for r in refunds):
        group.status = RefundGroup.Status.SUCCEEDED

    else:
        group.status = RefundGroup.Status.PROCESSING

    group.save(update_fields=["status", "updated_at"])
