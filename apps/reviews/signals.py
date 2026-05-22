from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver

from apps.destinations.services.cache_service import bump_version
from apps.reviews.models import HotelReaction, HotelReview


@receiver(post_save, sender=HotelReaction)
@receiver(post_delete, sender=HotelReaction)
def invalidate_hotels_cache_by_reaction(sender, instance, **kwargs):
    bump_version(
        f"hotels_version:{instance.hotel.destination_id}"
    )


@receiver(post_save, sender=HotelReview)
@receiver(post_delete, sender=HotelReview)
def invalidate_hotels_cache_by_review(sender, instance, **kwargs):
    bump_version(f"hotel_detail_version:{instance.hotel_id}")
