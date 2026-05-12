import stripe
import logging

from django.conf import settings
from django.http import HttpResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from apps.booking.models import Booking
from apps.booking.services.paid_amount_validate import (
    BookingPaymentValidationService,
    BookingFullPaymentValidationService
)
from apps.payments.models import StripeWebhookEvent
from apps.main.services.htmx_utils import render_with_htmx
from apps.payments.services.payment_handler import (
    handle_checkout_completed,
    handle_payment_succeeded,
    handle_payment_failed,
    handle_checkout_expired,
    handle_refund_updated
)
from apps.payments.services.payment_service import PaymentService
from apps.payments.services.stripe_service import StripeCheckoutService

logger = logging.getLogger(__name__)


def create_checkout_session_view(request, booking_id: int, payment_type: str):

    booking = get_object_or_404(Booking, id=booking_id)

    if payment_type == "partial":
        amount = booking.price_per_night_snapshot

        BookingPaymentValidationService.validate_partial_payment_amount(
            booking=booking, amount=amount
        )
    elif payment_type == "full":

        if booking.paid_amount > 0:
            amount = booking.remaining_amount
        else:
            amount = booking.total_price

        BookingFullPaymentValidationService.validate_full_payment_amount(
            booking=booking, amount=amount
        )

    else:
        raise Http404("Invalid payment type")

    payment = PaymentService.create_payment(
        booking=booking,
        amount=amount,
        payment_type=payment_type,
    )

    checkout_session = (
        StripeCheckoutService.create_checkout_session(
            request=request, payment=payment,
        )
    )

    payment.stripe_payment_intent_id = checkout_session.payment_intent

    payment.stripe_checkout_session_id = checkout_session.id

    payment.stripe_checkout_url = checkout_session.url

    payment.save()

    return redirect(checkout_session.url)


def payment_success_view(request):
    context = {
        "title": "Travel & Relax - Payment Success",
        "page_name": "Payment Success"
    }

    return render_with_htmx(
        request=request,
        template_name="apps/payments/payment_success.html",
        context=context
    )


def payment_cancel_view(request, booking_id: int, payment_type: str):
    context = {
        "title": "Travel & Relax - Payment Cancel",
        "page_name": "Payment Cancel",
        "booking_id": booking_id,
        "payment_type": payment_type,
    }

    return render_with_htmx(
        request=request,
        template_name="apps/payments/payment_cancel.html",
        context=context
    )


@csrf_exempt
def stripe_webhook_view(request):
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")

    # --- Min logging ---
    logger.info("Received Stripe webhook")

    # 1. VERIFY SIGNATURE
    try:
        event = stripe.Webhook.construct_event(
            payload=payload,
            sig_header=sig_header,
            secret=settings.STRIPE_WEBHOOK_SECRET
        )
    except stripe.SignatureVerificationError:
        logger.warning("Invalid Stripe signature")
        return HttpResponse(status=400)
    except Exception as e:
        logger.exception(f"Webhook error: {e}")
        return HttpResponse(status=400)

    event_id = event["id"]
    event_type = event["type"]

    logger.warning(f"WEBHOOK EVENT: {event_type}")

    # 2. IDEMPOTENCY + GET OR CREATE (IMPORTANT IMPROVEMENT)
    webhook_event, created = StripeWebhookEvent.objects.get_or_create(
        event_id=event_id,
        defaults={
            "event_type": event_type,
            "payload": event.to_dict(),
            "is_processed": False
        }
    )

    if not created and webhook_event.is_processed:
        return HttpResponse(status=200)

    # 3. PROCESS EVENT
    SUPPORTED = {
        "checkout.session.completed",
        "checkout.session.expired",
        "payment_intent.succeeded",
        "payment_intent.payment_failed",

        # NEW
        "refund.updated",
    }

    if event_type not in SUPPORTED:
        return HttpResponse(status=200)

    try:
        if event_type == "checkout.session.completed":
            handle_checkout_completed(event=event)

        elif event_type == "payment_intent.succeeded":
            handle_payment_succeeded(event=event)

        elif event_type == "payment_intent.payment_failed":
            handle_payment_failed(event=event)

        elif event_type == "checkout.session.expired":
            handle_checkout_expired(event=event)

        elif event_type == "refund.updated":
            handle_refund_updated(event=event)

        # 4. MARK AS SUCCESS
        webhook_event.is_processed = True
        webhook_event.processed_at = timezone.now()
        webhook_event.processing_error = ""
        webhook_event.save(update_fields=[
            "is_processed",
            "processed_at",
            "processing_error"
        ])

    except Exception as e:
        logger.exception(f"Webhook processing failed: {e}")

        webhook_event.is_processed = False
        webhook_event.processing_error = str(e)
        webhook_event.save(update_fields=[
            "is_processed",
            "processing_error"
        ])

        return HttpResponse(status=500)

    return HttpResponse(status=200)
