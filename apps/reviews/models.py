from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

from apps.booking.models import Booking
from apps.destinations.models import Hotel


class HotelReview(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="hotel_reviews"
    )

    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE,
        related_name="review",
        null=True,
        blank=True
    )

    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.CASCADE,
        related_name="hotel_reviews"
    )

    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Parent"
    )

    rating = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )

    comment = models.TextField(blank=True)

    is_published = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "Hotel Review"
        verbose_name_plural = "Hotel Reviews"
        indexes = [
            models.Index(fields=["hotel", "is_published"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        if self.parent:
            return f"Reply by {self.user}"
        return f"{self.user} - {self.rating}★"

    def save(self, *args, **kwargs):
        self.full_clean()

        if self.parent:
            self.is_published = True

        super().save(*args, **kwargs)

    def clean(self):
        if not self.parent:
            # ROOT REVIEW
            if not self.booking:
                raise ValidationError("Root review must have booking")

            if self.rating is None:
                raise ValidationError("Root review must have rating")

            if self.hotel != self.booking.room.hotel:
                raise ValidationError("Hotel must match booking hotel")

            if self.booking.status != Booking.Status.COMPLETED:
                raise ValidationError("Review allowed only for completed bookings")

            if self.user != self.booking.user:
                raise ValidationError("User must match booking owner")

        else:
            # REPLY
            if self.booking:
                raise ValidationError("Reply cannot have booking")

            if self.rating is not None:
                raise ValidationError("Reply cannot have rating")

            if self.hotel != self.parent.hotel:
                raise ValidationError("Reply must belong to the same hotel")

            if self.parent.parent:
                raise ValidationError("Only one level of replies allowed")

            if self.user == self.parent.user:
                raise ValidationError("User cannot reply to own review")
