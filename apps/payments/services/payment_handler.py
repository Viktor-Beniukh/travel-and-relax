import logging

from django.db import transaction
from django.utils import timezone

from apps.payments.models import Payment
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
