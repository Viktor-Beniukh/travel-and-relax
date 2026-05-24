import pytest

from unittest.mock import patch, MagicMock

from django.test import RequestFactory

from apps.payments.views import stripe_webhook_view


@patch("apps.payments.views.stripe.Webhook.construct_event")
def test_webhook_invalid_signature(mock_construct):

    mock_construct.side_effect = Exception("Invalid signature")

    rf = RequestFactory()
    request = rf.post(
        "/webhook",
        data=b"{}",
        content_type="application/json",
        HTTP_STRIPE_SIGNATURE="bad_sig",
    )

    response = stripe_webhook_view(request)

    assert response.status_code == 400


@patch("apps.payments.views.handle_checkout_completed")
@patch("apps.payments.views.stripe.Webhook.construct_event")
@pytest.mark.django_db
def test_webhook_checkout_completed(mock_construct, mock_handler):

    event = MagicMock()
    event.__getitem__.side_effect = lambda k: {
        "id": "evt_1",
        "type": "checkout.session.completed",
    }[k]

    event.to_dict.return_value = {}

    mock_construct.return_value = event

    rf = RequestFactory()
    request = rf.post(
        "/webhook",
        data=b"{}",
        content_type="application/json",
        HTTP_STRIPE_SIGNATURE="sig",
    )

    response = stripe_webhook_view(request)

    assert response.status_code == 200
    mock_handler.assert_called_once()
