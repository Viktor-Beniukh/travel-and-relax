import stripe

from decimal import Decimal

from django.conf import settings
from django.urls import reverse

stripe.api_key = settings.STRIPE_SECRET_KEY


class StripeCheckoutService:

    @staticmethod
    def create_checkout_session(*, payment, request):

        checkout_session = stripe.checkout.Session.create(

            payment_method_types=["card"],

            line_items=[
                {
                    "price_data": {
                        "currency": payment.currency,
                        "product_data": {
                            "name": f"Booking #{payment.reference}",
                        },
                        "unit_amount": int(payment.amount * Decimal("100")),
                    },
                    "quantity": 1,
                }
            ],

            mode="payment",

            customer_email=payment.booking.customer_email,

            success_url=request.build_absolute_uri(
                reverse("payments:payment_success")
            ),

            cancel_url=request.build_absolute_uri(
                reverse(
                    "payments:payment_cancel",
                    kwargs={
                        "booking_id": payment.booking.id,
                        "payment_type": payment.payment_type,
                    }
                )
            ),

            metadata={
                "payment_id": str(payment.id),
                "booking_id": str(payment.booking.id),
            }
        )

        return checkout_session
