import pytest

from apps.payments.models import Payment
from apps.payments.services.payment_handler import handle_checkout_expired


@pytest.mark.django_db
class TestHandleCheckoutExpired:

    def test_checkout_expired_success(self, payment):
        payment.status = Payment.PaymentStatus.PENDING
        payment.save()

        event = {
            "data": {
                "object": {
                    "metadata": {
                        "payment_id": str(payment.id)
                    }
                }
            }
        }

        handle_checkout_expired(event)

        payment.refresh_from_db()

        assert payment.status == Payment.PaymentStatus.CANCELLED

    def test_checkout_expired_payment_not_found(self):
        event = {
            "data": {
                "object": {
                    "metadata": {
                        "payment_id": "999999"
                    }
                }
            }
        }

        handle_checkout_expired(event)  # should not fall

    def test_checkout_expired_not_pending(self, payment):
        payment.status = Payment.PaymentStatus.SUCCEEDED
        payment.save()

        event = {
            "data": {
                "object": {
                    "metadata": {
                        "payment_id": str(payment.id)
                    }
                }
            }
        }

        handle_checkout_expired(event)

        payment.refresh_from_db()

        assert payment.status == Payment.PaymentStatus.SUCCEEDED
