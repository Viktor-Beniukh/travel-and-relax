from django.contrib import admin
from django.utils.html import format_html

from apps.payments.models import Payment, StripeWebhookEvent, Refund


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "reference",
        "booking",
        "amount",
        "currency",
        "payment_type",
        "provider",
        "colored_status",
        "paid_at",
        "created_at",
    )

    list_filter = (
        "status",
        "payment_type",
        "provider",
        "currency",
        "created_at",
        "paid_at",
    )

    search_fields = (
        "reference",
        "booking__id",
        "booking__user__email",
        "booking__user__username",
        "stripe_payment_intent_id",
        "stripe_checkout_session_id",
    )

    readonly_fields = (
        "reference",
        "stripe_payment_intent_id",
        "stripe_checkout_session_id",
        "stripe_checkout_url",
        "metadata",
        "paid_at",
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)

    list_per_page = 25

    autocomplete_fields = ("booking",)

    fieldsets = (
        (
            "Payment Information",
            {
                "fields": (
                    "booking",
                    "reference",
                    "amount",
                    "currency",
                    "payment_type",
                    "provider",
                    "status",
                )
            },
        ),

        (
            "Stripe Information",
            {
                "fields": (
                    "stripe_payment_intent_id",
                    "stripe_checkout_session_id",
                    "stripe_checkout_url",
                ),
                "classes": ("collapse",),
            },
        ),

        (
            "Metadata",
            {
                "fields": (
                    "metadata",
                ),
                "classes": ("collapse",),
            },
        ),

        (
            "Dates",
            {
                "fields": (
                    "paid_at",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    @admin.display(description="Status")
    def colored_status(self, obj):
        colors = {
            "pending": "orange",
            "succeeded": "green",
            "failed": "red",
            "refunded": "blue",
            "cancelled": "gray",
        }

        color = colors.get(obj.status, "black")

        return format_html(
            '<strong style="color: {};">{}</strong>',
            color,
            obj.get_status_display()
        )


@admin.register(StripeWebhookEvent)
class StripeWebhookEventAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "event_id",
        "event_type",
        "created_at",
    )
    list_filter = (
        "event_type",
        "created_at",
    )


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "booking",
        "payment",
        "created_by",
        "amount",
        "reason",
        "status",
        "stripe_refund_id",
        "succeeded_at",
        "created_at",
    )
    list_filter = (
        "booking",
        "payment",
        "created_by",
        "status",
        "succeeded_at",
        "created_at",
    )

