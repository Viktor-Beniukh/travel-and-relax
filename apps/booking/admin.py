from django.contrib import admin

from rangefilter.filters import DateRangeFilter

from apps.booking.models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "customer",
        "room",
        "check_in",
        "check_out",
        "status",
        "guests_count",
        "total_price",
        "payment_status",
        "paid_amount",
        "remaining_amount",
        "created_at",
    )

    list_display_links = ("customer", "room")

    list_filter = (
        "status",
        "payment_status",
        ("check_in", DateRangeFilter),
        ("check_out", DateRangeFilter),
        ("created_at", DateRangeFilter),
    )

    search_fields = (
        "user__username",
        "room__name",
        "email",
        "phone",
        "full_name",
    )

    list_editable = ("status",)
    autocomplete_fields = ("room", "user")
    list_select_related = ("user", "room")
    readonly_fields = ("total_price", "created_at", "updated_at")

    ordering = ("-created_at",)

    def customer(self, obj):
        if obj.user:
            return obj.user.username
        return obj.email or "—"

    customer.short_description = "Customer"
    customer.admin_order_field = "user"
