import pytest

from unittest.mock import patch

from apps.payments.models import Payment
from apps.payments.services.payment_handler import handle_checkout_completed


@pytest.mark.django_db
class TestHandleCheckoutCompleted:

    @patch(
        "apps.notifications.tasks.email_tasks.send_booking_confirmed_email_task.delay"
    )
    @patch(
        "apps.booking.services.payment_sync.BookingPaymentSyncService.sync"
    )
    def test_handle_checkout_completed_success(
        self,
        mock_sync,
        mock_email_task,
        payment,
    ):
        mock_sync.return_value = {
            "status_changed": True,
            "new_status": "confirmed",
        }

        event = {
            "data": {
                "object": {
                    "payment_intent": "pi_123",
                    "metadata": {
                        "payment_id": str(payment.id),
                    }
                }
            }
        }

        handle_checkout_completed(event)

        payment.refresh_from_db()

        assert payment.status == Payment.PaymentStatus.SUCCEEDED

        assert payment.stripe_payment_intent_id == "pi_123"

        assert payment.paid_at is not None

        mock_sync.assert_called_once_with(
            booking=payment.booking
        )

        mock_email_task.assert_called_once_with(
            booking_id=payment.booking.id
        )
