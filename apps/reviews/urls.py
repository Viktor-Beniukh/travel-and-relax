from django.urls import path

from apps.reviews import views

app_name = "reviews"

urlpatterns = [
    path(
        "booking/<int:booking_id>/create/",
        views.create_hotel_review_view,
        name="review_create"
    ),
    path(
        "hotel/<int:hotel_id>/",
        views.get_hotel_reviews_view,
        name="hotel_review_block"
    ),
    path(
        "hotel/<int:hotel_id>/reaction/",
        views.hotel_reaction_view,
        name="hotel_reaction"
    ),
    path(
        "<int:review_id>/replies/",
        views.get_review_replies_view,
        name="replies_block"
    ),
]
