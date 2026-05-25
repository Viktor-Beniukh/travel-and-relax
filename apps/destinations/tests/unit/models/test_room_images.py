import pytest

from django.core.exceptions import ValidationError

from apps.destinations.models import RoomImage


@pytest.mark.django_db
class TestRoomImageModel:

    def test_str_method(self, room_image):
        assert str(room_image) == f"RoomImage #{room_image.id}"

    def test_only_one_main_image_allowed(self, room):
        RoomImage.objects.create(
            room=room,
            image="image_file.jpg",
            is_main=True
        )

        second = RoomImage(
            room=room,
            image="image_file.jpg",
            is_main=True
        )

        with pytest.raises(ValidationError):
            second.clean()

    def test_main_images_allowed_for_different_rooms(
        self, room, another_room,
    ):
        first = RoomImage.objects.create(
            room=room,
            image="image_file.jpg",
            is_main=True
        )

        second = RoomImage.objects.create(
            room=another_room,
            image="image_file.jpg",
            is_main=True
        )

        assert first.is_main is True
        assert second.is_main is True

    def test_image_tag_returns_html(self, room_image):
        html = room_image.image_tag()

        assert "<img" in html
        assert room_image.image.url in html

    def test_image_tag_returns_dash_without_image(self, room):
        image = RoomImage(room=room)

        assert image.image_tag() == "-"


@pytest.mark.django_db
class TestRoomImageOrder:

    def test_order_is_auto_incremented(self, room):
        first = RoomImage.objects.create(
            room=room,
            image="image_file.jpg"
        )

        second = RoomImage.objects.create(
            room=room,
            image="image_file.jpg"
        )

        assert first.order == 1
        assert second.order == 2

    def test_manual_order_is_preserved(self, room):
        image = RoomImage.objects.create(
            room=room,
            image="image_file.jpg",
            order=10
        )

        assert image.order == 10
