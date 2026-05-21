from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from apps.destinations.models import Destination
from apps.destinations.services.cache_service import bump_version


@receiver(post_save, sender=Destination)
@receiver(post_delete, sender=Destination)
def invalidate(sender, instance, **kwargs):
    bump_version("destinations_version")
