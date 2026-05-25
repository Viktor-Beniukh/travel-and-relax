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
        verbose_name="Parent",
        related_name="replies"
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

    def is_reply(self):
        return self.parent_id is not None

    def is_root(self):
        return self.parent_id is None

    def clean(self):
        if self.parent and self.parent.parent_id is not None:
            raise ValidationError("Nested replies are not allowed")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


class HotelReaction(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reactions"
    )
    hotel = models.ForeignKey(
        Hotel,
        on_delete=models.CASCADE,
        related_name="reactions"
    )

    is_like = models.BooleanField()  # True = like, False = dislike

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)
        verbose_name = "Hotel Reaction"
        verbose_name_plural = "Hotel Reactions"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "hotel"],
                name="unique_user_reaction_per_hotel"
            )
        ]

    def __str__(self):
        return f"Reaction ({self.user} - {self.hotel}):{self.is_like}"
