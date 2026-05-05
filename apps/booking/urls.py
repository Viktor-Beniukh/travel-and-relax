from django.urls import path

from apps.booking import views

app_name = "booking"

urlpatterns = [
    path("create/room/<int:room_id>/", views.create_booking_view, name="booking_create"),
    path("success/<int:booking_id>/", views.booking_success_view, name="success"),
]
