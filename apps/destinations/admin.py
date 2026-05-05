from django.contrib import admin
from django.utils import timezone
from django.utils.html import format_html

from apps.destinations.models import (
    Country,
    Amenity,
    Destination,
    HotelImage,
    Hotel,
    RoomImage,
    Room
)
from apps.pricing.models import RoomDiscount, SeasonalPrice
from apps.pricing.services.get_prices import display_price
from apps.pricing.services.pricing_service import PricingService


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ("name", "code")
    search_fields = ("name", "code")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Amenity)
class AmenityAdmin(admin.ModelAdmin):
    list_display = ("name", "icon")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = (
        "name", "country", "is_popular", "is_active"
    )
    list_filter = ("country", "is_popular", "is_active")
    search_fields = ("name", "country__name")
    autocomplete_fields = ("country",)
    prepopulated_fields = {"slug": ("name",)}


class HotelImageInline(admin.TabularInline):
    model = HotelImage
    extra = 1
    fields = ("image_tag", "image", "is_main", "order")
    readonly_fields = ("image_tag",)
    ordering = ("-is_main", "order")


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = (
        "name", "destination", "stars", "is_active"
    )
    list_filter = ("destination", "stars", "is_active")
    search_fields = ("name", "destination__name")
    autocomplete_fields = ("destination", "amenities")
    filter_horizontal = ("amenities",)
    prepopulated_fields = {"slug": ("name",)}

    inlines = [HotelImageInline]


class RoomImageInline(admin.TabularInline):
    model = RoomImage
    extra = 1
    fields = ("image_tag", "image", "is_main", "order")
    readonly_fields = ("image_tag",)
    ordering = ("-is_main", "order")


class SeasonalPriceInline(admin.TabularInline):
    model = SeasonalPrice
    extra = 0
    fields = (
        "name",
        "date_from",
        "date_to",
        "price_multiplier",
    )


class RoomDiscountInline(admin.TabularInline):
    model = RoomDiscount
    extra = 0
    fields = (
        "name",
        "discount_type",
        "value",
        "is_active",
    )


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "hotel",
        "capacity",
        "price_per_night",
        "preview_price",
        "is_available"
    )
    list_filter = ("hotel", "is_available", "capacity")
    search_fields = ("name", "hotel__name")
    autocomplete_fields = ("hotel", "amenities")
    filter_horizontal = ("amenities",)
    prepopulated_fields = {"slug": ("name",)}
    list_select_related = ("hotel",)

    inlines = [
        RoomImageInline,
        SeasonalPriceInline,
        RoomDiscountInline,
    ]

    @admin.display(description="Price comparison", ordering="price_per_night")
    def preview_price(self, obj):
        base = obj.price_per_night
        today = timezone.now().date()

        result = PricingService(obj, check_date=today).calculate()
        final = result["total"]

        if base == final:
            return display_price(base)

        return format_html(
            "<span style='text-decoration: line-through; color:#888;'>{}</span> → "
            "<strong style='color:#198754;' title='Base price adjusted by seasonal rates and best discount'>{}</strong>",
            display_price(base),
            display_price(final),
        )


@admin.register(HotelImage)
class HotelImageAdmin(admin.ModelAdmin):
    list_display = ("hotel", "image_tag", "is_main", "order")
    readonly_fields = ("image_tag",)
    ordering = ("-is_main", "order")


@admin.register(RoomImage)
class RoomImageAdmin(admin.ModelAdmin):
    list_display = ("room", "image_tag", "is_main", "order")
    readonly_fields = ("image_tag",)
    ordering = ("-is_main", "order")
