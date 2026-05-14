from datetime import timedelta

from apps.booking.models import Booking
from apps.booking.rules.schema import Rule


RULES = [
    # 1. CONFIRMED → ACTIVE
    Rule(
        name="activate_booking",
        from_status=Booking.Status.CONFIRMED,
        to_status=Booking.Status.ACTIVE,
        reason="checkin_started",
        condition=lambda b, now: (
            b.check_in <= now < b.check_out
        ),
    ),

    # 2. ACTIVE → COMPLETED
    Rule(
        name="complete_booking",
        from_status=Booking.Status.ACTIVE,
        to_status=Booking.Status.COMPLETED,
        reason="checkout_completed",
        condition=lambda b, now: (
            b.check_out <= now
        ),
    ),

    # 3. ACTIVE → EXPIRED (unpaid after 1 day)
    Rule(
        name="expire_unpaid",
        from_status=Booking.Status.ACTIVE,
        to_status=Booking.Status.EXPIRED,
        reason="payment_overdue_during_stay",
        condition=lambda b, now: (
            b.payment_status == Booking.PaymentStatus.PARTIALLY_PAID
            and now >= b.check_in + timedelta(days=1)
        ),
    ),

    # 4. PENDING → EXPIRED (unpaid before 1 day)
    Rule(
        name="expire_unpaid_pending",
        from_status=Booking.Status.PENDING,
        to_status=Booking.Status.EXPIRED,
        reason="no_payment_before_checkin",
        condition=lambda b, now: (
            b.payment_status == Booking.PaymentStatus.PENDING
            and now >= b.check_in - timedelta(days=1)
        ),
    )
]
