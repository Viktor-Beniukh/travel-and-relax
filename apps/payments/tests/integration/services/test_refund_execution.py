import pytest

from decimal import Decimal

from unittest.mock import patch

from apps.payments.services.refunds.stripe_refunds import RefundExecutionService
from apps.payments.models import RefundGroup


@patch("apps.payments.services.refunds.stripe_refunds.RefundCalculationService.calculate")
@patch("apps.payments.services.refunds.stripe_refunds.stripe.Refund.create")
def test_execute_idempotency(mock_stripe, mock_calc, booking, refund_factory, payment):

    group = RefundGroup.objects.create(
        booking=booking,
        status=RefundGroup.Status.PROCESSING,
        refund_amount=Decimal("100.00")
    )

    # already has refunds
    refund_factory(
        booking=booking,
        payment=payment,
        group=group,
        status="SUCCEEDED"
    )

    booking.refund_group = group

    result = RefundExecutionService.execute(booking)

    assert result is not None

    mock_calc.assert_not_called()
    mock_stripe.assert_not_called()


@patch("apps.payments.services.refunds.stripe_refunds.stripe.Refund.create")
@patch("apps.payments.services.refunds.stripe_refunds.update_refund_group")
@patch("apps.payments.services.refunds.stripe_refunds.RefundCalculationService.calculate")
def test_execute_success_flow(mock_calc, mock_update, mock_stripe, booking, payment):

    mock_calc.return_value = type("obj", (), {
        "refund_amount": Decimal("100"),
        "reason": "test",
        "payments": [payment],
        "metadata": {},
    })

    mock_stripe.return_value = type("StripeRefund", (), {
        "id": "re_123",
        "status": "succeeded",
        "failure_reason": None,
    })

    result = RefundExecutionService.execute(booking)

    assert len(result) == 1

    mock_stripe.assert_called_once()
    mock_update.assert_called_once()


@patch("apps.payments.services.refunds.stripe_refunds.stripe.Refund.create")
@patch("apps.payments.services.refunds.stripe_refunds.RefundCalculationService.calculate")
def test_execute_stripe_failure(mock_calc, mock_stripe, booking, payment):

    mock_calc.return_value = type("obj", (), {
        "refund_amount": Decimal("100"),
        "reason": "test",
        "payments": [payment],
        "metadata": {},
    })

    mock_stripe.side_effect = Exception("Stripe error")

    with pytest.raises(Exception):
        RefundExecutionService.execute(booking)


@patch("apps.payments.services.refunds.stripe_refunds.stripe.Refund.create")
@patch("apps.payments.services.refunds.stripe_refunds.RefundCalculationService.calculate")
def test_execute_split_refund(mock_calc, mock_stripe, booking, payment_factory):

    p1 = payment_factory(booking=booking, amount=60)
    p2 = payment_factory(booking=booking, amount=50)

    mock_calc.return_value = type("obj", (), {
        "refund_amount": Decimal("100"),
        "reason": "test",
        "payments": [p1, p2],
        "metadata": {},
    })

    mock_stripe.side_effect = [
        type("StripeRefund", (), {
            "id": "re_1",
            "status": "succeeded",
            "failure_reason": None,
        })(),
        type("StripeRefund", (), {
            "id": "re_2",
            "status": "succeeded",
            "failure_reason": None,
        })(),
    ]

    refunds = RefundExecutionService.execute(booking)

    assert len(refunds) == 2
