import logging

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from phonenumber_field.modelfields import PhoneNumberField

from apps.booking.services.room_availability import is_room_available
from apps.booking.services.status_transition import can_transition
from apps.destinations.models import Room
from apps.pricing.services.calculate_booking_price import calculate_booking_total_price

logger = logging.getLogger(__name__)


class Booking(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        CONFIRMED = "confirmed", "Confirmed"
        ACTIVE = "active", "Active"
        CANCELLED = "cancelled", "Cancelled"
        COMPLETED = "completed", "Completed"
        EXPIRED = "expired", "Expired"

    class PaymentStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        PARTIALLY_PAID = "partially_paid", "Partially Paid"
        PAID = "paid", "Paid"
        REFUNDED = "refunded", "Refunded"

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

    last_note_update = models.DateTimeField(null=True, blank=True)
    last_note_read = models.DateTimeField(null=True, blank=True)

    payment_status = models.CharField(
        max_length=30,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING
    )
    paid_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )
    remaining_amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )
    paid_until = models.DateField(
        null=True, blank=True
    )
    price_per_night_snapshot = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )
    cancelled_at = models.DateTimeField(null=True, blank=True)
    review_opened_at = models.DateTimeField(null=True, blank=True)
    status_reason = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["room", "check_in", "check_out"]),
        ]

    def __str__(self):
        return f"{self.room} | {self.check_in} → {self.check_out}"

    def save(self, *args, **kwargs):
        self.full_clean()

        if not self.pk:
            should_recalculate = True
        else:
            old = Booking.objects.only(
                "room_id", "check_in", "check_out"
            ).get(pk=self.pk)
            should_recalculate = (
                    old.room_id != self.room_id
                    or old.check_in != self.check_in
                    or old.check_out != self.check_out
            )

        if should_recalculate:
            result = calculate_booking_total_price(
                room=self.room,
                check_in=self.check_in,
                check_out=self.check_out
            )
            self.total_price = result.total

            if not self.pk or not self.payments.exists():
                self.remaining_amount = self.total_price

        super().save(*args, **kwargs)

    def clean(self):
        if self.guests_count > self.room.capacity:
            raise ValidationError("Guests exceed room capacity")

        if not self.check_in or not self.check_out:
            raise ValidationError("Check-in and check-out are required")

        if self.check_in >= self.check_out:
            raise ValidationError("Check-out must be after check-in")

        if not is_room_available(
                self.room, self.check_in, self.check_out, self.pk
        ):
            raise ValidationError("Room is already booked for selected dates")

        if not self.user:
            if not self.email or not self.full_name:
                raise ValidationError("Guest bookings require name and email")

    @property
    def has_unread_notes(self):
        return (
                self.last_note_update and
                (
                        not self.last_note_read or
                        self.last_note_update > self.last_note_read
                )
        )

    @property
    def nights(self):
        if self.check_in and self.check_out:
            return (self.check_out - self.check_in).days
        return 0

    def change_status(
        self, new_status, *, by_system=False, changed_by=None, reason=None
    ):
        if self.status == new_status:
            return

        # 🔒 guard against race conditions
        if self.status in [self.Status.EXPIRED, self.Status.COMPLETED]:
            raise ValueError("Final status cannot be changed")

        if not can_transition(self.status, new_status):
            raise ValueError("Invalid status transition")

        if new_status == self.Status.CANCELLED:

            if by_system:
                if not self.can_be_cancelled_system():
                    raise ValueError("System cannot cancel in this state")
            else:
                if not self.can_user_cancel():
                    raise ValueError("User cannot cancel booking")

            self.cancelled_at = timezone.now()

        old_status = self.status
        self.status = new_status
        self.status_reason = reason

        self.save(update_fields=[
            "status", "cancelled_at", "updated_at", "status_reason"
        ])

        self._run_status_hooks(
            old_status=old_status,
            new_status=new_status,
            changed_by=changed_by
        )

    def _run_status_hooks(self, old_status, new_status, changed_by=None):
        if old_status == self.Status.PENDING and new_status == self.Status.CONFIRMED:
            self.on_confirmed()

        if new_status == self.Status.CANCELLED:
            self.on_cancelled(
                old_status=old_status, changed_by=changed_by
            )

        if new_status == self.Status.COMPLETED:
            self.on_completed()

        if new_status == self.Status.EXPIRED:
            self.on_expired()

    def on_confirmed(self):
        logger.info(f"Booking {self.id} confirmed")
        # while empty, but then:
        # - email
        # - лог

    def on_cancelled(self, old_status, changed_by=None):
        from apps.payments.models import RefundGroup
        from apps.payments.services.refunds.stripe_refunds import RefundExecutionService

        logger.info(f"Booking {self.id} cancelled")

        # Refund only for paid bookings
        if old_status not in [
            self.Status.CONFIRMED,
            self.Status.ACTIVE,
        ]:
            return

            # 🔥 GUARD (VERY IMPORTANT)
        if hasattr(self, "refund_group"):
            if self.refund_group.status in [
                RefundGroup.Status.PROCESSING,
                RefundGroup.Status.SUCCEEDED
            ]:
                return

        logger.warning("REFUND EXECUTION STARTED")
        RefundExecutionService.execute(
            booking=self, created_by=changed_by
        )

    def on_completed(self):
        logger.info(f"Booking {self.id} completed")

        self.review_opened_at = timezone.now()
        self.save(update_fields=["review_opened_at"])

    def on_expired(self):
        logger.info(f"Booking {self.id} expired due to unpaid balance")

        # optional:
        # - lock room availability
        # - notify user
        # - trigger partial refund rules

    def can_user_cancel(self):
        return (
                self.status in [self.Status.PENDING, self.Status.CONFIRMED]
                and self.check_in > timezone.now().date()
        )

    def can_be_cancelled_system(self):
        return self.status in [
            self.Status.PENDING,
            self.Status.CONFIRMED,
            self.Status.ACTIVE,
        ]

    def can_review(self):
        return (
                self.review_opened_at is not None
                and not hasattr(self, "review")
        )

    def can_be_expired(self):
        return (
                self.status == self.Status.CONFIRMED
                and self.payment_status == self.PaymentStatus.PARTIALLY_PAID
        )

    @property
    def customer_email(self):
        return self.user.email if self.user else self.email

    @property
    def customer_name(self):
        return self.user.full_name if self.user else self.full_name
