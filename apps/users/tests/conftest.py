import pytest

from datetime import date, timedelta

from apps.blog.models import Post
from apps.booking.models import Booking


@pytest.fixture
def user_booking_factory():

    def create_booking(user, room, days_offset=0):
        today = date.today()

        return Booking.objects.create(
            user=user,
            room=room,
            status="pending",
            check_in=today + timedelta(days=days_offset),
            check_out=today + timedelta(days=days_offset + 2),
        )

    return create_booking


@pytest.fixture
def user_post_factory():

    def create_post(user, index):

        return Post.objects.create(
            title=f"Test Post {index}",
            content=f"Content for Test Post {index}",
            owner=user,
        )

    return create_post
