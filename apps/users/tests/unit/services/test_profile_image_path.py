import uuid

from unittest.mock import patch

from apps.users.services.profile_image import profile_image_file_path


@patch("apps.users.services.profile_image.uuid.uuid4")
def test_profile_image_file_path(mock_uuid, user):
    mock_uuid.return_value = uuid.UUID("12345678-1234-5678-1234-567812345678")

    instance = type("obj", (), {"user": user})

    filename = profile_image_file_path(instance, "myphoto.jpg")

    assert filename.endswith(".jpg")
    assert "uploads/profile_pics/" in filename
    assert user.username in filename
