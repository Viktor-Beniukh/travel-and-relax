from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q, Max
from django.utils.html import format_html

from apps.destinations.services.generate_slug import generate_unique_slug
from apps.destinations.services.images_path import (
    destination_image_file_path,
    hotel_image_file_path,
    room_image_file_path
)


class Country(models.Model):
    name = models.CharField(max_length=255, unique=True, db_index=True)
    slug = models.SlugField(unique=True)
    code = models.CharField(max_length=5, unique=True)  # UA, PL, etc.

    class Meta:
        ordering = ["name"]
        verbose_name = "Country"
        verbose_name_plural = "Countries"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if self.code:
            self.code = self.code.upper()

        if not self.slug:
            self.slug = generate_unique_slug(
                model=Country, value=self.name
            )

        super().save(*args, **kwargs)


class Amenity(models.Model):
    name = models.CharField(max_length=255, unique=True)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=100, blank=True)  # kind of "bi-wifi"

    class Meta:
        ordering = ["name"]
        verbose_name = "Amenity"
        verbose_name_plural = "Amenities"

    def __str__(self):
        return f"{self.name} ({self.icon})" if self.icon else self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = generate_unique_slug(
                model=Amenity, value=self.name
            )

        super().save(*args, **kwargs)


class Destination(models.Model):
    name = models.CharField(max_length=255, db_index=True)
    slug = models.SlugField()
    country = models.ForeignKey(
        Country, on_delete=models.CASCADE, related_name="destinations"
    )
    description = models.TextField(blank=True)
    image = models.ImageField(
        upload_to=destination_image_file_path, blank=True
    )

    is_popular = models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["name", "country"],
                name="unique_name_per_country"
            ),
            models.UniqueConstraint(
                fields=["slug", "country"],
                name="unique_slug_per_country"
            )
        ]

    def __str__(self):
        return f"{self.name}, {self.country.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            qs = Destination.objects.filter(country=self.country)
            self.slug = generate_unique_slug(
                model=Destination, value=self.name, queryset=qs
            )

        super().save(*args, **kwargs)


class Hotel(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField()
    address = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    destination = models.ForeignKey(
        Destination, on_delete=models.CASCADE, related_name="hotels"
    )
    stars = models.PositiveSmallIntegerField(default=3)
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    amenities = models.ManyToManyField(
        Amenity, blank=True, related_name="hotels"
    )

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["name", "destination"],
                name="unique_name_per_destination"
            ),
            models.UniqueConstraint(
                fields=["slug", "destination"],
                name="unique_slug_per_destination"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.destination.name}, {self.destination.country.name})"

    def save(self, *args, **kwargs):
        if not self.slug:
            qs = Hotel.objects.filter(destination=self.destination)
            self.slug = generate_unique_slug(
                model=Hotel, value=self.name, queryset=qs
            )

        super().save(*args, **kwargs)

    @property
    def rating_label(self):
        rating = getattr(self, "average_rating", None)

        if rating is None:
            return None

        if rating >= 4.5:
            return "Excellent"

        if rating >= 4:
            return "Very Good"

        if rating >= 3:
            return "Good"

        if rating >= 2:
            return "Average"

        return "Poor"


class Room(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField()
    description = models.TextField(blank=True)
    capacity = models.PositiveSmallIntegerField()  # number of clients
    price_per_night = models.DecimalField(max_digits=10, decimal_places=2)
    hotel = models.ForeignKey(
        Hotel, on_delete=models.CASCADE, related_name="rooms"
    )
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    notes = models.TextField(blank=True)
    views_count = models.PositiveIntegerField(default=0)

    amenities = models.ManyToManyField(
        Amenity, blank=True, related_name="rooms"
    )

    last_note_update = models.DateTimeField(null=True, blank=True)
    last_note_read = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["name", "hotel"],
                name="unique_name_per_hotel"
            ),
            models.UniqueConstraint(
                fields=["slug", "hotel"],
                name="unique_slug_per_hotel"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.hotel.name})"

    def save(self, *args, **kwargs):
        if not self.slug:
            qs = Room.objects.filter(hotel=self.hotel)
            self.slug = generate_unique_slug(
                model=Room, value=self.name, queryset=qs
            )

        super().save(*args, **kwargs)

    @property
    def has_unread_notes(self):
        return (
                self.last_note_update and
                (
                        not self.last_note_read or
                        self.last_note_update > self.last_note_read
                )
        )


class HotelImage(models.Model):
    hotel = models.ForeignKey(
        Hotel, on_delete=models.CASCADE, related_name="images"
    )
    image = models.ImageField(
        upload_to=hotel_image_file_path
    )
    is_main = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["-is_main", "order"]
        verbose_name = "Hotel Image"
        verbose_name_plural = "Hotel Images"
        constraints = [
            models.UniqueConstraint(
                fields=["hotel"],
                condition=Q(is_main=True),
                name="unique_main_image_per_hotel"
            )
        ]

    def __str__(self):
        return f"HotelImage #{self.id}"

    def clean(self):
        if not self.hotel_id:
            return

        if self.is_main:
            qs = HotelImage.objects.filter(hotel_id=self.hotel_id, is_main=True)

            if self.pk:
                qs = qs.exclude(pk=self.pk)

            if qs.exists():
                raise ValidationError("Only one main hotel image allowed.")

    def save(self, *args, **kwargs):
        if self._state.adding and self.order == 0:
            max_order = HotelImage.objects.filter(
                hotel=self.hotel
            ).aggregate(max_order=Max("order"))["max_order"]

            self.order = (max_order or 0) + 1

        super().save(*args, **kwargs)

    def image_tag(self):
        if self.image:
            return format_html(
                '<img src="{}" style="height: 70px; width: 100px; object-fit: cover; border-radius: 5px;" />',
                self.image.url
            )
        return "-"


class RoomImage(models.Model):
    room = models.ForeignKey(
        Room, on_delete=models.CASCADE, related_name="images"
    )
    image = models.ImageField(
        upload_to=room_image_file_path
    )
    is_main = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["-is_main", "order"]
        verbose_name = "Room Image"
        verbose_name_plural = "Room Images"
        constraints = [
            models.UniqueConstraint(
                fields=["room"],
                condition=Q(is_main=True),
                name="unique_main_image_per_room"
            )
        ]

    def __str__(self):
        return f"RoomImage #{self.id}"

    def clean(self):
        if not self.room_id:
            return

        if self.is_main:
            qs = RoomImage.objects.filter(room_id=self.room_id, is_main=True)
            if self.pk:
                qs = qs.exclude(pk=self.pk)

            if qs.exists():
                raise ValidationError("Only one main room image allowed.")

    def save(self, *args, **kwargs):
        if self._state.adding and self.order == 0:
            max_order = RoomImage.objects.filter(
                room=self.room
            ).aggregate(max_order=Max("order"))["max_order"]

            self.order = (max_order or 0) + 1

        super().save(*args, **kwargs)

    def image_tag(self):
        if self.image:
            return format_html(
                '<img src="{}" style="height: 70px; width: 100px; object-fit: cover; border-radius: 5px;" />',
                self.image.url
            )
        return "-"
