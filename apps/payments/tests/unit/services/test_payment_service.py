import pytest

from decimal import Decimal

from apps.payments.models import Payment
from apps.payments.services.payment_service import PaymentService


@pytest.mark.django_db
class TestPaymentService:

    def test_create_payment_success(self, booking):
        payment = PaymentService.create_payment(
            booking=booking,
            amount=Decimal("150.00"),
        )

        assert Payment.objects.count() == 1

        assert payment.booking == booking
        assert payment.amount == Decimal("150.00")

        assert payment.payment_type == Payment.PaymentType.FULL
        assert payment.currency == Payment.CurrencyType.USD

    def test_create_payment_with_custom_values(self, booking):
        payment = PaymentService.create_payment(
            booking=booking,
            amount=Decimal("50.00"),
            payment_type=Payment.PaymentType.PARTIAL,
            currency=Payment.CurrencyType.EUR,
        )

        assert payment.payment_type == Payment.PaymentType.PARTIAL
        assert payment.currency == Payment.CurrencyType.EUR
