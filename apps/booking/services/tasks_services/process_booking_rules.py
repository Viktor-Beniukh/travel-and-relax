import logging

from apps.booking.rules.rules import RULES
from apps.booking.rules.engine import BookingRuleEngine
from apps.booking.models import Booking

logger = logging.getLogger(__name__)


def process_booking_rules_job():
    bookings = Booking.objects.filter(
        status__in=[
            Booking.Status.PENDING,
            Booking.Status.CONFIRMED,
            Booking.Status.ACTIVE,
        ]
    )

    engine = BookingRuleEngine(rules=RULES)

    result = engine.run(bookings=bookings)

    logger.info(f"Rule engine finished: {result}")

    return result
