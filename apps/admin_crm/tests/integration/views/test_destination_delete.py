import os

import pytest

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.destinations.models import Destination


@pytest.mark.django_db
def test_destination_delete_view_success(
    client,
    admin_user,
    destination,
):
    client.force_login(admin_user)

    destination_id = destination.id

    response = client.post(
        reverse(
            "admin_crm:destination_delete",
            kwargs={"destination_id": destination_id},
        )
    )

    assert response.status_code == 200
    assert not Destination.objects.filter(id=destination_id).exists()


@pytest.mark.django_db
def test_destination_delete_view_not_found(
    client,
    admin_user,
):
    client.force_login(admin_user)

    response = client.post(
        reverse(
            "admin_crm:destination_delete",
            kwargs={"destination_id": 999999},
        )
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_destination_delete_view_removes_image(
    client,
    admin_user,
    country,
):
    client.force_login(admin_user)

    image = SimpleUploadedFile(
        "test.jpg",
        b"file_content",
        content_type="image/jpeg",
    )

    destination = Destination.objects.create(
        name="Paris",
        country=country,
        description="Test",
        image=image,
    )

    image_path = destination.image.path

    assert os.path.exists(image_path)

    client.post(
        reverse(
            "admin_crm:destination_delete",
            kwargs={"destination_id": destination.id},
        )
    )

    assert not os.path.exists(image_path)
    assert not Destination.objects.filter(
        id=destination.id
    ).exists()
