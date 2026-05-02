from django.core.cache import cache

from apps.main.models import Review


def get_cached_reviews():
    reviews = cache.get("reviews_is_checked")

    if not reviews:
        reviews = list(
            Review.objects.filter(is_checked=True, is_published=True)
            .select_related("user", "user__profile")
        )
        cache.set("reviews_is_checked", reviews, timeout=60 * 15)

    return reviews
