from django.db.models.signals import post_save, post_delete, m2m_changed
from django.dispatch import receiver

from apps.destinations.models import (
    Destination,
    Hotel,
    Room,
    HotelImage,
    RoomImage, Country
)
from apps.destinations.services.cache_service import bump_version


@receiver(post_save, sender=Country)
@receiver(post_delete, sender=Country)
def invalidate_objects_cache_by_country(sender, instance, **kwargs):
    bump_version("destinations_version")
    bump_version("crm_destinations")
    bump_version("crm_destinations_select")
    bump_version("crm_hotels")
    bump_version("crm_rooms")


@receiver(post_save, sender=Destination)
@receiver(post_delete, sender=Destination)
def invalidate_destinations_cache(sender, instance, **kwargs):
    bump_version("destinations_version")
    bump_version("crm_destinations")
    bump_version("crm_destinations_select")
    bump_version(f"crm_destination_detail:{instance.id}")


@receiver(post_save, sender=Hotel)
@receiver(post_delete, sender=Hotel)
def invalidate_hotels_cache(sender, instance, **kwargs):
    bump_version(f"hotels_version:{instance.destination_id}")
    bump_version(f"rooms_version:{instance.id}")
    bump_version(f"hotel_detail_version:{instance.id}")
    bump_version("crm_hotels")
    bump_version("crm_hotels_select")
    bump_version(f"crm_hotel_detail:{instance.id}")


@receiver(post_save, sender=HotelImage)
@receiver(post_delete, sender=HotelImage)
def invalidate_hotels_cache_by_image(sender, instance, **kwargs):
    bump_version(f"hotels_version:{instance.hotel.destination_id}")
    bump_version(f"hotel_detail_version:{instance.hotel_id}")
    bump_version(f"crm_hotel_detail:{instance.hotel_id}")


@receiver(post_save, sender=Room)
@receiver(post_delete, sender=Room)
def invalidate_rooms_cache(sender, instance, **kwargs):
    bump_version(f"rooms_version:{instance.hotel_id}")
    bump_version(f"room_detail_version:{instance.id}")
    bump_version("crm_rooms")
    bump_version(f"crm_room_detail:{instance.id}")


@receiver(post_save, sender=RoomImage)
@receiver(post_delete, sender=RoomImage)
def invalidate_rooms_cache_by_image(sender, instance, **kwargs):
    bump_version(f"rooms_version:{instance.room.hotel_id}")
    bump_version(f"room_detail_version:{instance.room_id}")
    bump_version(f"crm_room_detail:{instance.room_id}")


@receiver(m2m_changed, sender=Hotel.amenities.through)
def invalidate_hotels_cache_with_amenities(sender, instance, action, pk_set, **kwargs):
    if action in ["post_add", "post_remove", "post_clear"]:
        bump_version(f"hotel_detail_version:{instance.id}")
        bump_version(f"crm_hotel_detail:{instance.id}")


@receiver(m2m_changed, sender=Room.amenities.through)
def invalidate_rooms_cache_with_amenities(sender, instance, action, pk_set, **kwargs):
    if action in ["post_add", "post_remove", "post_clear"]:
        bump_version(f"room_detail_version:{instance.id}")
        bump_version(f"hotel_detail_version:{instance.hotel_id}")
        bump_version(f"crm_room_detail:{instance.id}")
