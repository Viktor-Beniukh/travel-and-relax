from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from phonenumber_field.modelfields import PhoneNumberField

from apps.booking.services.room_availability import is_room_available
from apps.destinations.models import Room
from apps.pricing.services.calculate_booking_price import calculate_booking_total_price


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"
        COMPLETED = "completed", "Completed"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookings",
        null=True,
        blank=True
    )
    email = models.EmailField(blank=True)
    phone = PhoneNumberField(max_length=20, blank=True)
    full_name = models.CharField(max_length=255, blank=True)

    room = models.ForeignKey(
        Room, on_delete=models.CASCADE, related_name="bookings"
    )
    check_in = models.DateField()
    check_out = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        db_index=True
    )
    guests_count = models.PositiveSmallIntegerField(default=1)
    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["room", "check_in", "check_out"]),
        ]

    def __str__(self):
        return f"{self.room} | {self.check_in} → {self.check_out}"

    def save(self, *args, **kwargs):
        self.full_clean()

        if self.check_in and self.check_out:
            self.total_price = calculate_booking_total_price(
                room=self.room,
                check_in=self.check_in,
                check_out=self.check_out
            )

        super().save(*args, **kwargs)

    def clean(self):
        if self.guests_count > self.room.capacity:
            raise ValidationError("Guests exceed room capacity")

        if self.check_in >= self.check_out:
            raise ValidationError("Check-out must be after check-in")

        if not is_room_available(
                self.room, self.check_in, self.check_out, self.pk
        ):
            raise ValidationError("Room is already booked for selected dates")
