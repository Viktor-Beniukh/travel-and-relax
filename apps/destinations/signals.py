from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from apps.destinations.models import Destination, Hotel
from apps.destinations.services.cache_service import bump_version


@receiver(post_save, sender=Destination)
@receiver(post_delete, sender=Destination)
def invalidate_destinations_cache(sender, instance, **kwargs):
    bump_version("destinations_version")


@receiver(post_save, sender=Hotel)
@receiver(post_delete, sender=Hotel)
def invalidate_hotels_cache(sender, instance, **kwargs):
    bump_version(f"hotels_version:{instance.destination_id}")
