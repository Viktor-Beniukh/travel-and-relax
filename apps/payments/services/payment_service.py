from decimal import Decimal

from apps.payments.models import Payment


class PaymentService:

    @staticmethod
    def create_payment(
        *,
        booking,
        amount: Decimal,
        payment_type: str = Payment.PaymentType.FULL,
        currency: str = Payment.CurrencyType.USD,
    ) -> Payment:

        payment = Payment.objects.create(
            booking=booking,
            amount=amount,
            payment_type=payment_type,
            currency=currency,
        )

        return payment
