from django.db import models

from apps.booking.models import Booking


class NotificationLog(models.Model):
    class EventType(models.TextChoices):
        BOOKING_CREATED = "booking_created"
        BOOKING_CONFIRMED = "booking_confirmed"
        PAYMENT_SUCCESS = "payment_success"
        REFUND_PROCESSED = "refund_processed"
        REMINDER_CHECKIN = "reminder_checkin"

    class Channel(models.TextChoices):
        EMAIL = "email"

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE)
    event_type = models.CharField(max_length=50, choices=EventType.choices)
    channel = models.CharField(
        max_length=20,
        choices=Channel.choices,
        default=Channel.EMAIL
    )

    recipient_email = models.EmailField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "Notification Log"
        verbose_name_plural = "Notification Logs"
        constraints = [
            models.UniqueConstraint(
                fields=["booking", "event_type", "channel"],
                name="unique_booking_event_channel"
            )
        ]

    def __str__(self):
        return (
            f"{self.event_type} | "
            f"Booking #{self.booking_id} | "
            f"{self.channel} | "
            f"{self.recipient_email}"
        )
