import pytest

from decimal import Decimal

from apps.payments.models import Payment, Refund, RefundGroup


@pytest.fixture
def payment(db, booking):
    return Payment.objects.create(
        booking=booking,
        amount=Decimal("300.00")
    )


@pytest.fixture
def refund(db, booking, payment, refund_group):
    return Refund.objects.create(
        booking=booking,
        payment=payment,
        refund_group=refund_group,
        amount=Decimal("50.00")
    )


@pytest.fixture
def refund_group(db, booking):
    return RefundGroup.objects.create(
        booking=booking,
        refund_amount=Decimal("50.00")
    )


@pytest.fixture
def refund_factory():
    def create_refund(
        booking, payment, group, status, amount=100, reason=None
    ):
        return Refund.objects.create(
            booking=booking,
            payment=payment,
            refund_group=group,
            status=status,
            amount=amount,
            reason=reason or Refund.Reason.EARLY_CANCELLATION,
        )
    return create_refund
