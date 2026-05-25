import pytest

from django.db.utils import IntegrityError
from django.utils import timezone

from apps.destinations.models import Room


@pytest.mark.django_db
class TestRoomModel:

    def test_slug_is_generated(self, hotel):
        room = Room.objects.create(
            name="Deluxe Room",
            hotel=hotel,
            capacity=2,
            price_per_night=100
        )

        assert room.slug == "deluxe-room"

    def test_str_method(self, room):
        assert str(room) == f"{room.name} ({room.hotel.name})"

    def test_room_name_must_be_unique_per_hotel(
        self, hotel
    ):
        Room.objects.create(
            name="Suite",
            hotel=hotel,
            capacity=2,
            price_per_night=200
        )

        with pytest.raises(IntegrityError):
            Room.objects.create(
                name="Suite",
                hotel=hotel,
                capacity=4,
                price_per_night=300
            )


@pytest.mark.django_db
class TestRoomUnreadNotes:

    def test_has_unread_notes_when_never_read(self, room):
        room.last_note_update = timezone.now()
        room.last_note_read = None

        assert room.has_unread_notes is True

    def test_has_unread_notes_when_updated_after_read(self, room):
        now = timezone.now()

        room.last_note_read = now
        room.last_note_update = now + timezone.timedelta(minutes=5)

        assert room.has_unread_notes is True

    def test_has_no_unread_notes_when_read_after_update(self, room):
        now = timezone.now()

        room.last_note_update = now
        room.last_note_read = now + timezone.timedelta(minutes=5)

        assert room.has_unread_notes is False

    def test_has_no_unread_notes_without_updates(self, room):
        room.last_note_update = None
        room.last_note_read = None

        assert room.has_unread_notes is False
