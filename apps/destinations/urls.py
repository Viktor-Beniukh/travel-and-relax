from django.urls import path

from apps.destinations import views

app_name = "destinations"

urlpatterns = [
    path("", views.get_all_destinations_view, name="destination_list"),
    path("block/", views.get_block_destinations_view, name="destinations_block"),
    path(
        "hotel/<int:hotel_id>/rooms/",
        views.get_hotel_rooms_view,
        name="hotel_rooms_block"
    ),
    path(
        "<int:destination_id>/hotels/",
        views.get_destination_hotels_view,
        name="hotels_block"
    ),
    path(
        "<str:destination_slug>/",
        views.get_destination_detail_view,
        name="destination_detail"
    ),
    path(
        "<str:destination_slug>/<str:hotel_slug>/",
        views.get_hotel_detail_view,
        name="hotel_detail"
    ),
    path(
        "<str:destination_slug>/hotels/<str:hotel_slug>/rooms/<str:room_slug>/",
        views.get_room_detail_view,
        name="room_detail"
    ),
]
