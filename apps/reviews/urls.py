from django.urls import path

from apps.reviews import views

app_name = "reviews"

urlpatterns = [
    path(
        "booking/<int:booking_id>/create/",
        views.create_hotel_review_view,
        name="review_create"
    ),
]
