import pytest


@pytest.mark.django_db
class TestRoomDetailView:

    def test_views_count_increments(
        self,
        client,
        room,
        hotel,
        destination,
    ):
        url = f"/destinations/{destination.slug}/hotels/{hotel.slug}/rooms/{room.slug}/"

        initial = room.views_count

        response = client.get(url)

        room.refresh_from_db()

        assert response.status_code == 200
        assert room.views_count == initial + 1

    def test_views_count_atomic_update(
            self,
            client,
            room,
            destination,
            hotel,
    ):
        url = f"/destinations/{destination.slug}/hotels/{hotel.slug}/rooms/{room.slug}/"

        client.get(url)
        client.get(url)

        room.refresh_from_db()

        assert room.views_count == 2
