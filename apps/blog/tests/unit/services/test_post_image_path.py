import pytest

from pathlib import Path

from apps.blog.models import post_image_file_path


@pytest.mark.django_db
def test_post_image_file_path_generates_valid_path():
    class MockInstance:
        title = "My Test Post"

    filename = "image.jpg"

    path = post_image_file_path(MockInstance(), filename)

    path_obj = Path(path)

    assert path_obj.parts[0] == "uploads"
    assert path_obj.parts[1] == "posts"
    assert "my-test-post" in path_obj.parts
    assert path.endswith(".jpg")
