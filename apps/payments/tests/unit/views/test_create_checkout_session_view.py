from unittest.mock import patch, MagicMock
from django.test import RequestFactory

from apps.payments.views import create_checkout_session_view
from apps.payments.models import Payment


@patch("apps.payments.views.StripeCheckoutService.create_checkout_session")
@patch("apps.payments.services.payment_service.PaymentService.create_payment")
def test_create_checkout_session_view(
    mock_create_payment,
    mock_stripe_session,
    booking,
):

    rf = RequestFactory()
    request = rf.get("/")

    payment = Payment(id=1, booking=booking, amount=100)
    payment.stripe_payment_intent_id = None

    mock_create_payment.return_value = payment

    mock_session = MagicMock()
    mock_session.id = "cs_test_1"
    mock_session.url = "https://stripe.test/checkout"
    mock_session.payment_intent = "pi_123"

    mock_stripe_session.return_value = mock_session

    response = create_checkout_session_view(
        request,
        booking_id=booking.id,
        payment_type="full",
    )

    # redirect
    assert response.status_code == 302
    assert response.url == "https://stripe.test/checkout"

    # payment updated
    payment.refresh_from_db()

    assert payment.stripe_checkout_url == "https://stripe.test/checkout"
    assert payment.stripe_checkout_session_id == "cs_test_1"
    assert payment.stripe_payment_intent_id == "pi_123"
