from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.booking.models import Booking


class Command(BaseCommand):
    help = "Mark confirmed bookings as completed if check-out date has passed"

    def handle(self, *args, **kwargs):
        today = timezone.now().date()

        bookings = Booking.objects.filter(
            status=Booking.Status.CONFIRMED,
            check_out__lt=today
        ).only("id", "status", "check_out")

        count = bookings.count()

        for booking in bookings:
            try:
                booking.change_status(Booking.Status.COMPLETED)
            except ValueError:
                continue

        self.stdout.write(
            self.style.SUCCESS(f"Completed {count} bookings")
        )
