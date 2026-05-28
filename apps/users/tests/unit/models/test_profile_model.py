import pytest
import tempfile

from PIL import Image

from django.core.files.uploadedfile import SimpleUploadedFile

from apps.users.models import Profile


@pytest.mark.django_db
def test_profile_created_for_user(user):
    profile = user.profile

    assert profile.user == user
    assert Profile.objects.count() == 1


@pytest.mark.django_db
def test_profile_str_representation(user):
    profile = user.profile

    assert str(profile) == f"Profile #{profile.id}: User ({user})"


@pytest.mark.django_db
def test_profile_one_to_one_constraint(user):

    with pytest.raises(Exception):
        Profile.objects.create(user=user)


@pytest.mark.django_db
def test_profile_image_resizes(user):
    image = Image.new("RGB", (800, 800))

    tmp_file = tempfile.NamedTemporaryFile(suffix=".jpg")
    image.save(tmp_file)
    tmp_file.seek(0)

    uploaded_file = SimpleUploadedFile(
        name="test.jpg",
        content=tmp_file.read(),
        content_type="image/jpeg"
    )

    profile = user.profile
    profile.image = uploaded_file
    profile.save()

    profile.refresh_from_db()

    assert profile.image is not None

    img = Image.open(profile.image.path)

    assert img.width <= 300
    assert img.height <= 300


@pytest.mark.django_db
def test_profile_save_does_not_fail(user):
    profile = user.profile

    assert profile.id is not None
