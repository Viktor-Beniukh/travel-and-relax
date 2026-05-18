import logging

from datetime import timedelta

from django.utils import timezone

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


def booking_reminders_check_in_job():
    bookings = list(
        Booking.objects.filter(
            status=Booking.Status.CONFIRMED,
            check_in=timezone.localdate() + timedelta(days=3),
        ).select_related(
            "user",
            "room",
            "room__hotel",
        )
    )

    total_bookings = len(bookings)

    success_count = 0
    failed_count = 0
    failed_booking_ids = []

    for booking in bookings:
        try:
            NotificationService.notify(
                event=NotificationService.Event.REMINDER_CHECKIN,
                booking=booking
            )

            success_count += 1

            logger.info(
                f"Reminder check-in email sent for booking {booking.id}"
            )

        except Exception as e:
            failed_count += 1
            failed_booking_ids.append(booking.id)

            logger.exception(
                f"Error sending reminder check-in email for booking {booking.id}: {e}"
            )
            continue

    result = {
        "total_bookings": total_bookings,
        "success_count": success_count,
        "failed_count": failed_count,
        "failed_booking_ids": failed_booking_ids,
    }

    logger.info(f"Check-in reminder job finished: {result}")

    return result
