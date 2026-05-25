import logging

from django.utils import timezone

from apps.booking.models import Booking
from apps.payments.models import RefundGroup
from apps.booking.services.status_transition import can_transition
from apps.payments.services.refunds.stripe_refunds import RefundExecutionService

logger = logging.getLogger(__name__)


class BookingService:

    @staticmethod
    def change_status(
        booking: Booking,
        new_status,
        *,
        by_system=False,
        changed_by=None,
        reason=None
    ):
        if booking.status == new_status:
            return booking

        if booking.status in [Booking.Status.EXPIRED, Booking.Status.COMPLETED]:
            raise ValueError("Final status cannot be changed")

        if not can_transition(
                old_status=booking.status, new_status=new_status
        ):
            raise ValueError("Invalid status transition")

        old_status = booking.status

        if new_status == Booking.Status.CANCELLED:
            BookingService._handle_cancel(
                booking=booking,
                old_status=old_status,
                by_system=by_system,
                changed_by=changed_by
            )

        booking.status = new_status
        booking.status_reason = reason

        booking.save(update_fields=[
            "status",
            "cancelled_at",
            "updated_at",
            "status_reason"
        ])

        BookingService._run_hooks(
            booking=booking,
            old_status=old_status,
            new_status=new_status,
        )

        return booking

    @staticmethod
    def _handle_cancel(booking, old_status, by_system, changed_by):
        if by_system:
            if not booking.can_be_cancelled_system():
                raise ValueError("System cannot cancel in this state")
        else:
            if not booking.can_user_cancel():
                raise ValueError("User cannot cancel booking")

        booking.cancelled_at = timezone.now()

        logger.info(f"Booking {booking.id} cancelled")

        if old_status not in [
            booking.Status.CONFIRMED,
            booking.Status.ACTIVE,
        ]:
            return

        # refund guard
        if hasattr(booking, "refund_group"):
            if booking.refund_group.status in [
                RefundGroup.Status.PROCESSING,
                RefundGroup.Status.SUCCEEDED
            ]:
                return

        logger.warning("REFUND EXECUTION STARTED")
        RefundExecutionService.execute(
            booking=booking,
            created_by=changed_by
        )

    @staticmethod
    def _run_hooks(booking, old_status, new_status):

        if (
                old_status == Booking.Status.PENDING and
                new_status == Booking.Status.CONFIRMED
        ):
            BookingService.on_confirmed(booking=booking)

        if new_status == Booking.Status.COMPLETED:
            BookingService.on_completed(booking=booking)

        if new_status == Booking.Status.EXPIRED:
            BookingService.on_expired(booking=booking)

    @staticmethod
    def on_confirmed(booking):
        logger.info(f"Booking {booking.id} confirmed")

    @staticmethod
    def on_completed(booking):
        logger.info(f"Booking {booking.id} completed")

        booking.review_opened_at = timezone.now()
        booking.save(update_fields=["review_opened_at"])

    @staticmethod
    def on_expired(booking):
        logger.info(f"Booking {booking.id} expired due to unpaid balance")
