from django.contrib import admin

from apps.reviews.models import HotelReview, HotelReaction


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


@admin.register(HotelReaction)
class HotelReactionAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "hotel",
        "reaction_type",
        "created_at"
    )
    readonly_fields = ("user", "created_at")
    list_filter = ("is_like", "hotel", "created_at")
    search_fields = (
        "user__email",
        "user__first_name",
        "user__last_name",
        "hotel__name",
    )
    ordering = ("-created_at",)
    date_hierarchy = "created_at"

    @admin.display(description="Reaction")
    def reaction_type(self, obj):
        if obj.is_like is True:
            return "👍 Like"
        return "👎 Dislike"
