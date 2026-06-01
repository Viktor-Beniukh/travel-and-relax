import pytest

from unittest.mock import patch

from django.urls import reverse

from apps.destinations.models import HotelImage


@pytest.mark.django_db
def test_hotel_image_delete_view_success(
    client,
    admin_user,
    hotel_image,
):
    client.force_login(admin_user)

    image_id = hotel_image.id

    response = client.get(
        reverse(
            "admin_crm:hotel_image_delete",
            kwargs={"image_id": image_id},
        )
    )

    assert response.status_code == 200
    assert not HotelImage.objects.filter(id=image_id).exists()


@pytest.mark.django_db
def test_hotel_image_delete_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.get(
        reverse(
            "admin_crm:hotel_image_delete",
            kwargs={"image_id": 999999},
        )
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_hotel_image_delete_view_returns_hotel_in_context(
    client,
    admin_user,
    hotel_image,
):
    client.force_login(admin_user)

    hotel = hotel_image.hotel

    response = client.get(
        reverse(
            "admin_crm:hotel_image_delete",
            kwargs={"image_id": hotel_image.id},
        )
    )

    assert response.status_code == 200
    assert response.context["hotel"].id == hotel.id


@pytest.mark.django_db
def test_hotel_image_delete_removes_file(
    client,
    admin_user,
    hotel_image,
):
    client.force_login(admin_user)

    image_path = hotel_image.image.path

    with patch(
        "apps.admin_crm.views.os.path.isfile",
        return_value=True,
    ):
        with patch(
            "apps.admin_crm.views.os.remove"
        ) as mock_remove:

            response = client.get(
                reverse(
                    "admin_crm:hotel_image_delete",
                    kwargs={"image_id": hotel_image.id},
                )
            )

    assert response.status_code == 200
    mock_remove.assert_called_once_with(image_path)
