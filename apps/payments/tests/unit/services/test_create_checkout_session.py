import pytest

from decimal import Decimal
from unittest.mock import patch, Mock

from apps.payments.services.stripe_service import StripeCheckoutService


@pytest.mark.django_db
class TestStripeCheckoutService:

    @patch("apps.payments.services.stripe_service.stripe.checkout.Session.create")
    def test_create_checkout_session(
        self,
        mock_session_create,
        payment,
        rf,
    ):
        request = rf.get("/")

        mock_checkout_session = Mock()
        mock_checkout_session.id = "cs_test_123"

        mock_session_create.return_value = mock_checkout_session

        result = StripeCheckoutService.create_checkout_session(
            payment=payment,
            request=request,
        )

        assert result == mock_checkout_session

        mock_session_create.assert_called_once()

        _, kwargs = mock_session_create.call_args

        assert kwargs["payment_method_types"] == ["card"]

        assert kwargs["mode"] == "payment"

        assert kwargs["customer_email"] == payment.booking.customer_email

        assert kwargs["metadata"] == {
            "payment_id": str(payment.id),
            "booking_id": str(payment.booking.id),
        }

        assert kwargs["line_items"][0]["price_data"]["unit_amount"] == (
            int(payment.amount * Decimal("100"))
        )

        assert (
            kwargs["line_items"][0]["price_data"]["product_data"]["name"]
            == f"Booking #{payment.reference}"
        )
