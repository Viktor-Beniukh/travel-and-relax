from django.contrib import admin

from rangefilter.filters import DateRangeFilter

from apps.notifications.models import NotificationLog


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "booking",
        "event_type",
        "channel",
        "recipient_email",
        "sent_at",
        "created_at",
    )

    list_filter = (
        "event_type",
        "channel",
        ("sent_at", DateRangeFilter),
        ("created_at", DateRangeFilter),
    )

    ordering = ("-created_at",)
