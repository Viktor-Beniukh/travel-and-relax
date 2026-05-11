from decimal import Decimal

from django.core.exceptions import ValidationError


class BookingPaymentValidationService:
    @staticmethod
    def validate_partial_payment_amount(booking, amount):
        if amount <= 0:
            raise ValidationError(
                "Amount must be positive."
            )

        price_per_night = (
            booking.price_per_night_snapshot
        )

        if amount < price_per_night:
            raise ValidationError(
                "Minimum partial payment is one night."
            )

        remainder = amount % price_per_night

        if remainder.quantize(Decimal("0.01")) != Decimal("0.00"):
            raise ValidationError(
                "Partial payment must match full night price."
            )

        if amount > booking.remaining_amount:
            raise ValidationError(
                "Payment exceeds remaining amount."
            )


class BookingFullPaymentValidationService:
    @staticmethod
    def validate_full_payment_amount(booking, amount):

        if amount <= 0:
            raise ValidationError(
                "Amount must be positive."
            )

        if booking.remaining_amount <= 0:
            raise ValidationError(
                "Booking is already fully paid."
            )

        if amount != booking.remaining_amount:
            raise ValidationError(
                "Full payment must equal remaining amount."
            )
