import pytest

from django.utils import timezone

from apps.payments.models import Payment
from apps.payments.services.payment_handler import handle_payment_failed


@pytest.mark.django_db
class TestHandlePaymentFailed:

    def test_handle_payment_failed_success(
        self,
        payment,
    ):
        payment.stripe_payment_intent_id = "pi_123"
        payment.status = Payment.PaymentStatus.SUCCEEDED
        payment.paid_at = timezone.now()
        payment.save()

        event = {
            "data": {
                "object": {
                    "id": "pi_123",
                }
            }
        }

        handle_payment_failed(event)

        payment.refresh_from_db()

        assert payment.status == Payment.PaymentStatus.FAILED
        assert payment.paid_at is None

    def test_handle_payment_failed_payment_not_found(self):

        event = {
            "data": {
                "object": {
                    "id": "pi_unknown",
                }
            }
        }

        handle_payment_failed(event)
