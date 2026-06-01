import pytest

from django.urls import reverse

from apps.destinations.models import HotelImage


@pytest.mark.django_db
def test_hotel_image_upload_view_get(
    client,
    admin_user,
    hotel,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:hotel_image_upload",
            kwargs={"hotel_id": hotel.id},
        )
    )

    assert response.status_code == 200
    assert "image_form" in response.context
    assert response.context["hotel"] == hotel


@pytest.mark.django_db
def test_hotel_image_upload_view_create_image(
    client,
    admin_user,
    hotel,
    uploaded_image,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:hotel_image_upload",
            kwargs={"hotel_id": hotel.id},
        ),
        {
            "image": uploaded_image,
            "is_main": False,
            "order": 1,
        },
    )

    assert response.status_code == 200

    assert "image_form" in response.context

    hotel_image = HotelImage.objects.get(hotel=hotel)

    assert hotel_image.hotel == hotel
    assert hotel_image.order == 1
    assert hotel_image.is_main is False


@pytest.mark.django_db
def test_hotel_image_upload_view_replace_main_image(
    client,
    admin_user,
    hotel,
    uploaded_image,
    hotel_image
):

    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:hotel_image_upload",
            kwargs={"hotel_id": hotel.id},
        ),
        {
            "image": uploaded_image,
            "is_main": False,
            "order": 2,
        },
    )

    assert response.status_code == 200

    hotel_image.refresh_from_db()

    assert hotel_image.is_main is True

    new_image = (
        HotelImage.objects
        .exclude(id=hotel_image.id)
        .get()
    )

    assert new_image.is_main is False


@pytest.mark.django_db
def test_hotel_image_upload_view_not_found_hotel(
    client,
    admin_user,
    uploaded_image,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:hotel_image_upload",
            kwargs={"hotel_id": 999999},
        ),
        {
            "image": uploaded_image,
            "is_main": False,
            "order": 1,
        },
    )

    assert response.status_code == 404
