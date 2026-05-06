from django.contrib import admin

from apps.reviews.models import HotelReview


@admin.register(HotelReview)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "parent",
        "hotel",
        "booking",
        "rating",
        "is_published",
        "is_reply"
    )
    readonly_fields = ("user", "booking", "created_at", "updated_at")
    list_filter = ("is_published", "hotel",)
    search_fields = ("user__email", "user__first_name", "user__last_name")
    list_editable = ("is_published",)

    def is_reply(self, obj):
        return obj.parent is not None

    is_reply.boolean = True
