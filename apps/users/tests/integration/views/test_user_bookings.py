import pytest

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from apps.booking.models import Booking

User = get_user_model()


@pytest.mark.django_db
def test_user_bookings_view_requires_login(client):
    response = client.get(reverse("users:user_bookings"))

    assert response.status_code == 302


@pytest.mark.django_db
def test_user_bookings_view_returns_200(client, user):

    client.login(username=user.email, password="testpass123")

    response = client.get(reverse("users:user_bookings"))

    assert response.status_code == 200


@pytest.mark.django_db
def test_user_bookings_view_filters_by_user(client, user, other_user, room):
    Booking.objects.create(
        user=user,
        room=room,
        check_in=timezone.localdate() + timedelta(days=3),
        check_out=timezone.localdate() + timedelta(days=5),
        status="pending"
    )

    Booking.objects.create(
        user=other_user,
        room=room,
        check_in=timezone.localdate() + timedelta(days=10),
        check_out=timezone.localdate() + timedelta(days=13),
        status="pending"
    )

    client.login(username=user.email, password="testpass123")

    response = client.get(reverse("users:user_bookings"))

    bookings = response.context["bookings"]

    assert all(b.user == user for b in bookings)


@pytest.mark.django_db
def test_user_bookings_view_filters_by_status(client, user, room):
    Booking.objects.create(
        user=user,
        room=room,
        check_in=timezone.localdate() + timedelta(days=3),
        check_out=timezone.localdate() + timedelta(days=5),
        status="pending"
    )

    Booking.objects.create(
        user=user,
        room=room,
        check_in=timezone.localdate() + timedelta(days=10),
        check_out=timezone.localdate() + timedelta(days=13),
        status="confirmed"
    )

    client.login(username=user.email, password="testpass123")

    response = client.get(reverse("users:user_bookings") + "?status=confirmed")

    bookings = response.context["bookings"]

    assert all(b.status == "confirmed" for b in bookings)


@pytest.mark.django_db
def test_user_bookings_view_status_all_returns_all(client, user, room):
    Booking.objects.create(
        user=user,
        room=room,
        check_in=timezone.localdate() + timedelta(days=3),
        check_out=timezone.localdate() + timedelta(days=5),
        status="pending"
    )

    Booking.objects.create(
        user=user,
        room=room,
        check_in=timezone.localdate() + timedelta(days=10),
        check_out=timezone.localdate() + timedelta(days=13),
        status="confirmed"
    )

    client.login(username=user.email, password="testpass123")

    response = client.get(reverse("users:user_bookings") + "?status=all")

    bookings = response.context["bookings"]

    assert len(bookings.object_list) == 2


@pytest.mark.django_db
def test_user_bookings_view_pagination(client, user, room, user_booking_factory):

    for i in range(7):
        user_booking_factory(user=user, room=room, days_offset=i*3)

    client.login(username=user.email, password="testpass123")

    response = client.get(reverse("users:user_bookings"))

    page_obj = response.context["bookings"]

    assert page_obj.paginator.per_page == 5
    assert len(page_obj.object_list) == 5
