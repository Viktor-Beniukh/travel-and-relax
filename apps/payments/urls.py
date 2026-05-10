from django.urls import path

from apps.payments import views

app_name = "payments"

urlpatterns = [
    path(
        "checkout/<int:booking_id>/<str:payment_type>/",
        views.create_checkout_session_view,
        name="create_checkout_session",
    ),
    path(
        "success/",
        views.payment_success_view,
        name="payment_success",
    ),
    path(
        "cancel/<int:booking_id>/<str:payment_type>/",
        views.payment_cancel_view,
        name="payment_cancel",
    ),
    path(
        "webhook/stripe/",
        views.stripe_webhook_view,
        name="webhook_stripe",
    ),
]
