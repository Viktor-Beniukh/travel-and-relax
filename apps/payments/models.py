import uuid

from django.core.validators import MinValueValidator
from django.db import models

from apps.booking.models import Booking


class Payment(models.Model):

    class PaymentType(models.TextChoices):
        FULL = "full", "Full"
        PARTIAL = "partial", "Partial"

    class PaymentStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        SUCCEEDED = "succeeded", "Succeeded"
        FAILED = "failed", "Failed"
        REFUNDED = "refunded", "Refunded"
        CANCELLED = "cancelled", "Cancelled"

    class CurrencyType(models.TextChoices):
        USD = "usd", "USD"
        EUR = "eur", "EUR"
        UAH = "uah", "UAH"

    class PaymentProvider(models.TextChoices):
        STRIPE = "stripe", "Stripe"

    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name="payments"
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(1)]
    )

    currency = models.CharField(
        max_length=5,
        choices=CurrencyType.choices,
        default=CurrencyType.USD
    )

    payment_type = models.CharField(
        max_length=20,
        choices=PaymentType.choices,
        default=PaymentType.FULL
    )

    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING
    )

    provider = models.CharField(
        max_length=20,
        choices=PaymentProvider.choices,
        default=PaymentProvider.STRIPE
    )

    stripe_payment_intent_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        unique=True,
        db_index=True,
    )

    stripe_checkout_session_id = models.CharField(
        max_length=255, blank=True, null=True
    )

    stripe_checkout_url = models.URLField(
        max_length=500, blank=True, null=True
    )

    reference = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True
    )

    metadata = models.JSONField(
        default=dict, blank=True
    )

    paid_at = models.DateTimeField(
        null=True, blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["stripe_payment_intent_id"]),
        ]

    def __str__(self):
        return f"Payment {self.id} - {self.booking_id}"


class StripeWebhookEvent(models.Model):
    event_id = models.CharField(max_length=255, unique=True, db_index=True)
    event_type = models.CharField(max_length=100, db_index=True)
    payload = models.JSONField(default=dict)
    is_processed = models.BooleanField(default=False)
    processing_error = models.TextField(blank=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Stripe Webhook Event"
        verbose_name_plural = "Stripe Webhook Events"

    def __str__(self):
        return f"Webhook {self.id}: {self.event_type} | {self.event_id}"
