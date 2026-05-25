import pytest

from django.core.exceptions import ValidationError

from apps.destinations.models import HotelImage


@pytest.mark.django_db
class TestHotelImageModel:

    def test_str_method(self, hotel_image):
        assert str(hotel_image) == f"HotelImage #{hotel_image.id}"

    def test_only_one_main_image_allowed(self, hotel):
        HotelImage.objects.create(
            hotel=hotel,
            image="image_file.jpg",
            is_main=True
        )

        second = HotelImage(
            hotel=hotel,
            image="image_file.jpg",
            is_main=True
        )

        with pytest.raises(ValidationError):
            second.clean()

    def test_main_images_allowed_for_different_hotels(
        self, hotel, another_hotel
    ):
        first = HotelImage.objects.create(
            hotel=hotel,
            image="image_file.jpg",
            is_main=True
        )

        second = HotelImage.objects.create(
            hotel=another_hotel,
            image="image_file.jpg",
            is_main=True
        )

        assert first.is_main is True
        assert second.is_main is True

    def test_image_tag_returns_html(self, hotel_image):
        html = hotel_image.image_tag()

        assert "<img" in html
        assert hotel_image.image.url in html

    def test_image_tag_returns_dash_without_image(self, hotel):
        image = HotelImage(hotel=hotel)

        assert image.image_tag() == "-"


@pytest.mark.django_db
class TestHotelImageOrder:

    def test_order_is_auto_incremented(self, hotel):
        first = HotelImage.objects.create(
            hotel=hotel,
            image="image_file.jpg"
        )

        second = HotelImage.objects.create(
            hotel=hotel,
            image="image_file.jpg"
        )

        assert first.order == 1
        assert second.order == 2

    def test_manual_order_is_preserved(self, hotel):
        image = HotelImage.objects.create(
            hotel=hotel,
            image="image_file.jpg",
            order=10
        )

        assert image.order == 10
