import logging

from django.utils import timezone

from apps.notifications.models import NotificationLog
from apps.notifications.services.email_service import BookingEmailService

logger = logging.getLogger(__name__)


class NotificationService:
    class Event:
        BOOKING_CREATED = "booking_created"
        BOOKING_CONFIRMED = "booking_confirmed"
        PAYMENT_SUCCESS = "payment_success"
        REFUND_PROCESSED = "refund_processed"
        REMINDER_CHECKIN = "reminder_checkin"

    @staticmethod
    def notify(event: str, **kwargs):
        if event == NotificationService.Event.BOOKING_CREATED:
            return NotificationService._booking_created(booking=kwargs["booking"])

        elif event == NotificationService.Event.BOOKING_CONFIRMED:
            return NotificationService._booking_confirmed(booking=kwargs["booking"])

        elif event == NotificationService.Event.PAYMENT_SUCCESS:
            return NotificationService._payment_success(booking=kwargs["booking"])

        elif event == NotificationService.Event.REMINDER_CHECKIN:
            return NotificationService._reminder_checkin(booking=kwargs["booking"])

        elif event == NotificationService.Event.REFUND_PROCESSED:
            return NotificationService._refund_processed(refund_group=kwargs["refund_group"])

        else:
            raise ValueError(f"Unknown event: {event}")

    @staticmethod
    def _booking_created(booking):
        return NotificationService._send_email(
            booking=booking,
            event_type=NotificationLog.EventType.BOOKING_CREATED,
            template_service=BookingEmailService.send_booking_created_email,
        )

    @staticmethod
    def _booking_confirmed(booking):
        return NotificationService._send_email(
            booking=booking,
            event_type=NotificationLog.EventType.BOOKING_CONFIRMED,
            template_service=BookingEmailService.send_booking_confirmed_email,
        )

    @staticmethod
    def _refund_processed(refund_group):
        return NotificationService._send_email(
            booking=refund_group.booking,
            event_type=NotificationLog.EventType.REFUND_PROCESSED,
            template_service=BookingEmailService.send_refund_processed_email,
            refund_group=refund_group,
        )

    @staticmethod
    def _reminder_checkin(booking):
        return NotificationService._send_email(
            booking=booking,
            event_type=NotificationLog.EventType.REMINDER_CHECKIN,
            template_service=BookingEmailService.send_booking_reminder_check_in_email,
        )

    @staticmethod
    def _payment_success(booking):
        pass

    @staticmethod
    def _send_email(
        *,
        event_type,
        template_service,
        **kwargs,
    ):
        channel = NotificationLog.Channel.EMAIL

        booking = kwargs["booking"]

        log, created = NotificationLog.objects.get_or_create(
            booking=booking,
            event_type=event_type,
            channel=channel,
            defaults={
                "recipient_email": booking.customer_email
            }
        )

        if not created:
            return

        template_service(**kwargs)

        log.sent_at = timezone.now()
        log.save(update_fields=["sent_at"])
