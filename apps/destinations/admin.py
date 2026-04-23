from django.contrib import admin

from apps.destinations.models import (
    Country,
    Amenity,
    Destination,
    HotelImage,
    Hotel,
    RoomImage,
    Room
)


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
    readonly_fields = ("image_tag",)
    fields = ("image", "is_main", "order")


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
    readonly_fields = ("image_tag",)
    fields = ("image", "is_main", "order")


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = (
        "name", "hotel", "capacity", "price_per_night", "is_available"
    )
    list_filter = ("hotel", "is_available", "capacity")
    search_fields = ("name", "hotel__name")
    autocomplete_fields = ("hotel", "amenities")
    filter_horizontal = ("amenities",)
    prepopulated_fields = {"slug": ("name",)}

    inlines = [RoomImageInline]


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
