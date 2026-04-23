import os
import uuid

from django.utils.text import slugify


def destination_image_file_path(instance, filename):
    _, extension = os.path.splitext(filename)
    filename = f"{slugify(instance.name)}-{uuid.uuid4()}{extension}"

    return os.path.join(
        f"uploads/destinations/country/{instance.country.id}", filename
    )


def hotel_image_file_path(instance, filename):
    _, extension = os.path.splitext(filename)
    filename = f"{slugify(instance.hotel.name)}-{uuid.uuid4()}{extension}"

    return os.path.join(
        f"uploads/hotels/{instance.hotel.id}", filename
    )


def room_image_file_path(instance, filename):
    _, extension = os.path.splitext(filename)
    filename = f"{slugify(instance.room.name)}-{uuid.uuid4()}{extension}"

    return os.path.join(
        f"uploads/rooms/hotel/{instance.room.hotel.id}/{instance.room.id}", filename
    )
