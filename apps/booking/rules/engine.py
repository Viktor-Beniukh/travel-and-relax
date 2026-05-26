import logging

from django.db import transaction
from django.utils import timezone

from apps.booking.services.booking_service import BookingService

logger = logging.getLogger(__name__)


class BookingRuleEngine:
    def __init__(self, rules):
        self.rules = rules

    def run(self, bookings):
        now = timezone.now().date()

        processed = 0
        updated = 0
        skipped = []

        for booking in bookings:
            processed += 1

            matched_rule = False
            changed = False

            try:
                with transaction.atomic():
                    for rule in self.rules:

                        if booking.status != rule.from_status:
                            continue

                        matched_rule = True

                        if rule.condition(booking, now):
                            BookingService.change_status(
                                booking=booking,
                                new_status=rule.to_status,
                                by_system=True,
                                reason=rule.reason
                            )

                            updated += 1
                            changed = True

                            break

                if not matched_rule:
                    skipped.append({
                        "booking_id": booking.id,
                        "reason": "no_matching_status_rule",
                    })

                elif not changed:
                    skipped.append({
                        "booking_id": booking.id,
                        "reason": "condition_not_met",
                    })

            except Exception as e:
                logger.exception(
                    f"Booking {booking.id} processing failed: {e}"
                )

        return {
            "processed": processed,
            "updated": updated,
            "skipped_count": len(skipped),
        }
