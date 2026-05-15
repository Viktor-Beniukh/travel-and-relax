import logging

from apps.booking.models import Booking
from apps.notifications.services.notification_service import NotificationService

logger = logging.getLogger(__name__)


def booking_created_email_job(booking_id: int):
    try:
        booking = Booking.objects.select_related(
            "user",
            "room",
            "room__hotel",
        ).get(id=booking_id)

        NotificationService.notify(
            event=NotificationService.Event.BOOKING_CREATED,
            booking=booking
        )

        logger.info(
            f"Booking created email sent for booking {booking.id}"
        )

    except Booking.DoesNotExist:
        logger.warning(
            f"Booking {booking_id} does not exist"
        )

    except Exception as e:
        logger.exception(
            f"Error sending booking created email for booking {booking_id}: {e}"
        )
        raise


def booking_confirmed_email_job(booking_id: int):
    try:
        booking = Booking.objects.select_related(
            "user",
            "room",
            "room__hotel",
        ).get(id=booking_id)

        NotificationService.notify(
            event=NotificationService.Event.BOOKING_CONFIRMED,
            booking=booking
        )

        logger.info(
            f"Booking confirmed email sent for booking {booking.id}"
        )

    except Booking.DoesNotExist:
        logger.warning(
            f"Booking {booking_id} does not exist"
        )

    except Exception as e:
        logger.exception(
            f"Error sending booking confirmed email for booking {booking_id}: {e}"
        )
        raise
