from datetime import timedelta

from django.urls import reverse
from django.utils import timezone

from apps.booking.models import Booking


def test_cancel_booking_only_allows_post(client, booking):
    url = reverse("booking:user_cancel", args=[booking.id])

    response = client.get(url)

    assert response.status_code == 302


def test_cancel_booking_only_owner(client, booking, other_user):
    client.force_login(other_user)

    url = reverse("booking:user_cancel", args=[booking.id])

    response = client.post(url)

    assert response.status_code == 404


def test_cancel_booking_success(client, booking_user):
    booking_user.status = Booking.Status.PENDING
    booking_user.check_in = timezone.now().date() + timedelta(days=5)
    booking_user.check_out = timezone.now().date() + timedelta(days=7)
    booking_user.save()

    client.force_login(booking_user.user)

    url = reverse("booking:user_cancel", args=[booking_user.id])

    response = client.post(url)

    booking_user.refresh_from_db()

    assert response.status_code == 200
    assert booking_user.status == Booking.Status.CANCELLED


def test_cancel_booking_calls_change_status(client, booking_user, monkeypatch):
    client.force_login(booking_user.user)

    called = {}

    def fake_change_status(*args, **kwargs):
        called["used"] = True

    monkeypatch.setattr(
        "apps.booking.services.booking_service.BookingService.change_status",
        fake_change_status
    )

    url = reverse("booking:user_cancel", args=[booking_user.id])

    client.post(url)

    assert called["used"] is True


def test_cancel_booking_returns_partial_template(client, booking_user):
    booking_user.status = Booking.Status.PENDING
    booking_user.check_in = timezone.now().date() + timedelta(days=5)
    booking_user.check_out = timezone.now().date() + timedelta(days=7)
    booking_user.save()

    client.force_login(booking_user.user)

    url = reverse("booking:user_cancel", args=[booking_user.id])

    response = client.post(url)

    assert "apps/users/partials/profile_booking_row.html" in [
        t.name for t in response.templates
    ]


def test_cancel_booking_invalid_transition(client, booking_user, monkeypatch):
    client.force_login(booking_user.user)

    def raise_error(*args, **kwargs):
        raise ValueError("Invalid status transition")

    monkeypatch.setattr(
        "apps.booking.services.booking_service.BookingService.change_status",
        raise_error
    )

    url = reverse("booking:user_cancel", args=[booking_user.id])

    response = client.post(url)

    assert response.status_code == 400
    assert b"Invalid status transition" in response.content
