from django.urls import path

from apps.booking import views

app_name = "booking"

urlpatterns = [
    path("create/room/<int:room_id>/", views.create_booking_view, name="booking_create"),
    path("success/<int:booking_id>/", views.booking_success_view, name="success"),
    path(
        "rooms/<int:room_id>/price-preview/",
        views.booking_price_preview,
        name="booking_price_preview"
    ),
    path(
        "rooms/<int:room_id>/price-calendar/",
        views.booking_price_calendar_view,
        name="booking_price_calendar"
    ),
    path(
        "<int:booking_id>/user/cancel/",
        views.user_cancel_booking_view,
        name="user_cancel"
    ),
]
