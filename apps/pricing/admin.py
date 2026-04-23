from django.contrib import admin

from apps.pricing.models import RoomDiscount, SeasonalPrice


@admin.register(RoomDiscount)
class RoomDiscountAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "room",
        "discount_type",
        "value",
        "is_active",
        "created_at",
    )

    list_filter = (
        "discount_type",
        "is_active",
        "room",
    )

    search_fields = (
        "name",
        "room__name",
        "room__hotel__name",
    )

    autocomplete_fields = ("room",)

    fieldsets = (
        ("Main info", {
            "fields": (
                "name",
                "room",
                "is_active",
            )
        }),
        ("Discount", {
            "fields": (
                "discount_type",
                "value",
            )
        }),
    )
    ordering = ("-created_at",)


@admin.register(SeasonalPrice)
class SeasonalPriceAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "room",
        "date_from",
        "date_to",
        "price_multiplier",
        "multiplier_display",
        "period",
    )

    list_filter = (
        "room",
    )

    search_fields = (
        "name",
        "room__name",
        "room__hotel__name",
    )

    autocomplete_fields = ("room",)

    fieldsets = (
        ("Season info", {
            "fields": (
                "name",
                "room",
            )
        }),
        ("Period", {
            "fields": (
                "date_from",
                "date_to",
            )
        }),
        ("Pricing", {
            "fields": (
                "price_multiplier",
            )
        }),
    )
    ordering = ("-date_from",)

    @admin.display(description="Multiplier effect")
    def multiplier_display(self, obj):
        return f"x{obj.price_multiplier}"

    @admin.display(description="Active period")
    def period(self, obj):
        if obj.date_from and obj.date_to:
            return f"{obj.date_from:%Y-%m-%d} → {obj.date_to:%Y-%m-%d}"
        return "No limits"
