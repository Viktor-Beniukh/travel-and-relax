import pytest

from unittest.mock import patch

from django.utils import timezone

from apps.payments.models import Payment
from apps.payments.services.payment_handler import handle_payment_succeeded


@pytest.mark.django_db
class TestHandlePaymentSucceeded:

    @patch(
        "apps.booking.services.payment_sync.BookingPaymentSyncService.sync"
    )
    def test_handle_payment_succeeded(
        self,
        mock_sync,
        payment,
    ):
        payment.stripe_payment_intent_id = "pi_123"
        payment.status = Payment.PaymentStatus.PENDING
        payment.save()

        event = {
            "data": {
                "object": {
                    "id": "pi_123",
                }
            }
        }

        handle_payment_succeeded(event)

        payment.refresh_from_db()

        assert payment.status == Payment.PaymentStatus.SUCCEEDED
        assert payment.paid_at is not None

        mock_sync.assert_called_once_with(
            booking=payment.booking
        )

    @patch(
        "apps.booking.services.payment_sync.BookingPaymentSyncService.sync"
    )
    def test_handle_payment_succeeded_payment_not_found(
            self,
            mock_sync,
    ):
        event = {
            "data": {
                "object": {
                    "id": "pi_unknown",
                }
            }
        }

        handle_payment_succeeded(event)

        mock_sync.assert_not_called()

    @patch(
        "apps.booking.services.payment_sync.BookingPaymentSyncService.sync"
    )
    def test_handle_payment_succeeded_already_succeeded(
            self,
            mock_sync,
            payment,
    ):
        paid_at = timezone.now()

        payment.stripe_payment_intent_id = "pi_123"
        payment.status = Payment.PaymentStatus.SUCCEEDED
        payment.paid_at = paid_at
        payment.save()

        event = {
            "data": {
                "object": {
                    "id": "pi_123",
                }
            }
        }

        handle_payment_succeeded(event)

        payment.refresh_from_db()

        assert payment.status == Payment.PaymentStatus.SUCCEEDED
        assert payment.paid_at == paid_at

        mock_sync.assert_called_once_with(
            booking=payment.booking
        )
