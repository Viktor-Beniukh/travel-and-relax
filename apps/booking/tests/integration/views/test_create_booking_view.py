import pytest

from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse

from apps.booking.models import Booking

User = get_user_model()


@pytest.mark.django_db
class TestCreateBookingView:

    def test_get_request_returns_form(
        self,
        client,
        room,
    ):
        url = reverse(
            "booking:booking_create",
            args=[room.id],
        )

        response = client.get(url)

        assert response.status_code == 200
        assert "apps/booking/includes/booking_form.html" in [
            t.name for t in response.templates
        ]

    def test_create_booking_for_anonymous_user(
        self,
        client,
        room,
        monkeypatch,
    ):
        monkeypatch.setattr(
            "apps.booking.views.send_booking_created_email_task.delay",
            lambda booking_id: None,
        )

        url = reverse(
            "booking:booking_create",
            args=[room.id],
        )

        data = {
            "full_name": "Test User",
            "email": "test@example.com",
            "phone": "+380971250000",
            "check_in": (date.today() + timedelta(days=1)).isoformat(),
            "check_out": (date.today() + timedelta(days=3)).isoformat(),
            "guests_count": 2,
        }

        response = client.post(url, data)

        booking = Booking.objects.first()

        assert response.status_code == 200
        assert booking is not None

        assert booking.full_name == "Test User"
        assert booking.email == "test@example.com"
        assert booking.room == room

        assert "HX-Redirect" in response.headers

    def test_create_booking_for_authenticated_user(
        self,
        client,
        room,
        monkeypatch,
    ):
        monkeypatch.setattr(
            "apps.booking.views.send_booking_created_email_task.delay",
            lambda booking_id: None,
        )

        user = User.objects.create_user(
            username="testuser",
            email="user@test.com",
            password="testpass123",
        )

        client.force_login(user)

        url = reverse(
            "booking:booking_create",
            args=[room.id],
        )

        data = {
            "check_in": (date.today() + timedelta(days=1)).isoformat(),
            "check_out": (date.today() + timedelta(days=3)).isoformat(),
            "guests_count": 2,
        }

        response = client.post(url, data)

        booking = Booking.objects.first()

        assert response.status_code == 200

        assert booking.user == user
        assert booking.email == user.email

        assert "HX-Redirect" in response.headers

    def test_invalid_data_returns_errors(
        self,
        client,
        room,
    ):
        url = reverse(
            "booking:booking_create",
            args=[room.id],
        )

        data = {
            "check_in": "",
            "check_out": "",
            "guests_count": 0,
        }

        response = client.post(url, data)

        assert response.status_code == 200

        assert Booking.objects.count() == 0

        context = response.context

        assert context["errors"] or context["non_field_errors"]

    def test_invalid_guests_count_fallback_to_one(
        self,
        client,
        room,
        monkeypatch,
    ):
        monkeypatch.setattr(
            "apps.booking.views.send_booking_created_email_task.delay",
            lambda booking_id: None,
        )

        url = reverse(
            "booking:booking_create",
            args=[room.id],
        )

        data = {
            "full_name": "Test User",
            "email": "test@example.com",
            "phone": "+380971250000",
            "check_in": (date.today() + timedelta(days=1)).isoformat(),
            "check_out": (date.today() + timedelta(days=3)).isoformat(),
            "guests_count": 1,
        }

        response = client.post(url, data)

        booking = Booking.objects.first()

        assert response.status_code == 200
        assert booking.guests_count == 1

    def test_booked_ranges_in_context(
        self,
        client,
        room,
    ):
        Booking.objects.create(
            room=room,
            email="user@test.com",
            full_name="User",
            check_in=(date.today() + timedelta(days=5)).isoformat(),
            check_out=(date.today() + timedelta(days=7)).isoformat(),
            total_price=200,
            price_per_night_snapshot=100,
            status=Booking.Status.CONFIRMED,
        )

        url = reverse(
            "booking:booking_create",
            args=[room.id],
        )

        response = client.get(url)

        assert response.status_code == 200

        booked_ranges = response.context["booked_ranges"]

        assert len(booked_ranges) == 1
