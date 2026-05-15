from datetime import timedelta
from decimal import Decimal, ROUND_DOWN

from django.db.models import Sum

from apps.booking.models import Booking
from apps.payments.models import Payment


class BookingPaymentSyncService:

    @staticmethod
    def sync(booking):

        old_status = booking.status
        old_payment_status = booking.payment_status

        paid_amount = (
            booking.payments.filter(
                status=Payment.PaymentStatus.SUCCEEDED
            ).aggregate(
                total=Sum("amount")
            )["total"]
            or Decimal("0.00")
        )

        remaining_amount = booking.total_price - paid_amount

        if remaining_amount < 0:
            remaining_amount = Decimal("0.00")

        booking.paid_amount = paid_amount
        booking.remaining_amount = remaining_amount

        # payment status
        if paid_amount <= 0:
            booking.payment_status = Booking.PaymentStatus.PENDING

        elif remaining_amount > 0:
            booking.payment_status = Booking.PaymentStatus.PARTIALLY_PAID

        else:
            booking.payment_status = Booking.PaymentStatus.PAID

        # paid_until
        price_per_night = booking.price_per_night_snapshot

        if remaining_amount <= 0:
            booking.paid_until = booking.check_out

        elif paid_amount >= price_per_night:

            paid_nights = int(
                (paid_amount / price_per_night)
                .quantize(Decimal("1"), rounding=ROUND_DOWN)
            )

            booking.paid_until = (
                    booking.check_in + timedelta(days=paid_nights)
            )

        else:
            booking.paid_until = None

        # booking status
        if booking.payment_status == Booking.PaymentStatus.PAID:
            booking.status = Booking.Status.CONFIRMED

        elif booking.payment_status == Booking.PaymentStatus.PARTIALLY_PAID:
            if booking.status in (Booking.Status.PENDING, Booking.Status.EXPIRED):
                booking.status = Booking.Status.CONFIRMED

        status_changed = (
            old_status != booking.status
            or old_payment_status != booking.payment_status
        )

        Booking.objects.filter(id=booking.id).update(
            paid_amount=booking.paid_amount,
            remaining_amount=booking.remaining_amount,
            payment_status=booking.payment_status,
            paid_until=booking.paid_until,
            status=booking.status,
        )

        return {
            "status_changed": status_changed,
            "new_status": booking.status,
        }
