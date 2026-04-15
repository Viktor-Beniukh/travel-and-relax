from django.core.cache import cache
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from apps.main.models import Review


@receiver(post_save, sender=Review)
def clear_reviews_cache_on_save(sender, instance, created, **kwargs):
    cache.delete("reviews_is_checked")


@receiver(post_delete, sender=Review)
def clear_reviews_cache_on_delete(sender, instance, **kwargs):
    cache.delete("reviews_is_checked")
