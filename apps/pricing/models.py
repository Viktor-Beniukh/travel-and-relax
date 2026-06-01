from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

from apps.destinations.models import Room


class RoomDiscount(models.Model):
    class DiscountType(models.TextChoices):
        PERCENT = "percent", "Percent"
        FIXED = "fixed", "Fixed amount"

    name = models.CharField(max_length=255)
    discount_type = models.CharField(
        max_length=20, choices=DiscountType.choices
    )
    value = models.DecimalField(max_digits=10, decimal_places=2)
    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name="discounts"
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    date_from = models.DateField(null=True, blank=True)
    date_to = models.DateField(null=True, blank=True)
    priority = models.IntegerField(default=0, db_index=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Room Discount"
        verbose_name_plural = "Room Discounts"
        indexes = [
            models.Index(fields=["room", "is_active", "priority"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.room.name})"

    def clean(self):
        if self.value is not None and self.value < 0:
            raise ValidationError("Value cannot be negative")

        if (
                self.discount_type == self.DiscountType.PERCENT
                and (self.value is not None and self.value > 100)
        ):
            raise ValidationError("Percent cannot exceed 100%")

    @property
    def period(self):
        return f"{self.date_from} → {self.date_to}"


class SeasonalPrice(models.Model):
    name = models.CharField(max_length=255)
    room = models.ForeignKey(
        Room,
        on_delete=models.CASCADE,
        related_name="seasonal_prices"
    )

    date_from = models.DateField()
    date_to = models.DateField()

    price_multiplier = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("1.00"),
        validators=[
            MinValueValidator(Decimal("0.1")),
            MaxValueValidator(Decimal("5.0")),
        ]
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Seasonal Price"
        verbose_name_plural = "Seasonal Prices"
        indexes = [
            models.Index(fields=["room", "date_from", "date_to"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.room.name})"

    def clean(self):
        super().clean()

        if not self.room_id:
            return

        if not self.date_from or not self.date_to:
            return

        if self.date_from > self.date_to:
            raise ValidationError("date_from must be before date_to")

        overlapping = SeasonalPrice.objects.filter(
            room=self.room,
            date_from__lte=self.date_to,
            date_to__gte=self.date_from
        ).exclude(pk=self.pk)

        if overlapping.exists():
            raise ValidationError("Seasonal price periods cannot overlap")

    @property
    def period(self):
        return f"{self.date_from} → {self.date_to}"
