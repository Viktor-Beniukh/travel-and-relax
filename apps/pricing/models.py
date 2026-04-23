from django.core.exceptions import ValidationError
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

    class Meta:
        ordering = ["name"]
        verbose_name = "Room Discount"
        verbose_name_plural = "Room Discount"

    def __str__(self):
        return f"{self.name} ({self.room.name})"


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
        default=1.0
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Seasonal Price"
        verbose_name_plural = "Seasonal Prices"

    def __str__(self):
        return f"{self.name} ({self.room.name})"

    def clean(self):
        if self.date_from > self.date_to:
            raise ValidationError("date_from must be before date_to")
