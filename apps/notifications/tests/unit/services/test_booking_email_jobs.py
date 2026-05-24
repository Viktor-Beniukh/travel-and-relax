import pytest

from datetime import timedelta

from unittest.mock import patch

from django.utils import timezone

from apps.notifications.services.email_booking_jobs import (
    booking_created_email_job,
    booking_confirmed_email_job,
    booking_reminders_check_in_job
)
from apps.notifications.services.notification_service import NotificationService


@patch("apps.notifications.services.email_booking_jobs.NotificationService.notify")
def test_booking_created_job(mock_notify, booking):

    booking_created_email_job(booking.id)

    mock_notify.assert_called_once_with(
        event=NotificationService.Event.BOOKING_CREATED,
        booking=booking
    )


@patch("apps.notifications.services.email_booking_jobs.NotificationService.notify")
def test_booking_confirmed_job(mock_notify, booking):

    booking_confirmed_email_job(booking.id)

    mock_notify.assert_called_once_with(
        event=NotificationService.Event.BOOKING_CONFIRMED,
        booking=booking
    )


@patch("apps.notifications.services.email_booking_jobs.NotificationService.notify")
@pytest.mark.django_db
def test_booking_created_job_missing_booking(mock_notify):

    booking_created_email_job(999999)

    mock_notify.assert_not_called()


@patch("apps.notifications.services.email_booking_jobs.NotificationService.notify")
def test_reminder_job(mock_notify, booking_factory, room_factory, room, hotel):
    target_date = timezone.localdate() + timedelta(days=3)
    room2 = room_factory(hotel=hotel)

    booking1 = booking_factory(
        room=room,
        check_in=target_date,
        check_out=target_date + timedelta(days=3),
    )

    booking2 = booking_factory(
        room=room2,
        check_in=target_date,
        check_out=target_date + timedelta(days=3),
    )

    result = booking_reminders_check_in_job()

    assert mock_notify.call_count == 2

    assert result["total_bookings"] == 2
    assert result["success_count"] == 2
    assert result["failed_count"] == 0


@patch("apps.notifications.services.email_booking_jobs.NotificationService.notify")
def test_reminder_job_with_failure(mock_notify, booking_factory, room):
    target_date = timezone.localdate() + timedelta(days=3)

    booking1 = booking_factory(
        room=room,
        check_in=target_date,
        check_out=target_date + timedelta(days=3),
    )

    mock_notify.side_effect = Exception("fail")

    result = booking_reminders_check_in_job()

    assert result["failed_count"] == 1
    assert booking1.id in result["failed_booking_ids"]
