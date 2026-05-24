import pytest

from unittest.mock import patch

from apps.notifications.services.notification_service import NotificationService
from apps.notifications.models import NotificationLog


@patch("apps.notifications.services.notification_service.BookingEmailService.send_booking_created_email")
def test_booking_created_notification(mock_email, booking):

    NotificationLog.objects.all().delete()

    NotificationService.notify(
        NotificationService.Event.BOOKING_CREATED,
        booking=booking
    )

    log = NotificationLog.objects.get(booking=booking)

    # 1. email service called
    mock_email.assert_called_once_with(booking=booking)

    # 2. log created
    assert log.event_type == NotificationLog.EventType.BOOKING_CREATED
    assert log.sent_at is not None


@patch("apps.notifications.services.notification_service.BookingEmailService.send_booking_created_email")
def test_booking_created_notification_idempotency(mock_email, booking):

    NotificationService.notify(
        NotificationService.Event.BOOKING_CREATED,
        booking=booking
    )

    NotificationService.notify(
        NotificationService.Event.BOOKING_CREATED,
        booking=booking
    )

    # email only once
    assert mock_email.call_count == 1

    # only one log
    assert NotificationLog.objects.filter(booking=booking).count() == 1


@patch("apps.notifications.services.notification_service.BookingEmailService.send_booking_confirmed_email")
def test_booking_confirmed_notification(mock_email, booking):

    NotificationLog.objects.all().delete()

    NotificationService.notify(
        NotificationService.Event.BOOKING_CONFIRMED,
        booking=booking
    )

    log = NotificationLog.objects.get(booking=booking)

    # 1. email service called
    mock_email.assert_called_once_with(booking=booking)

    # 2. log created
    assert log.event_type == NotificationLog.EventType.BOOKING_CONFIRMED
    assert log.sent_at is not None


@patch("apps.notifications.services.notification_service.BookingEmailService.send_booking_confirmed_email")
def test_booking_confirmed_notification_idempotency(mock_email, booking):

    NotificationService.notify(
        NotificationService.Event.BOOKING_CONFIRMED,
        booking=booking
    )

    NotificationService.notify(
        NotificationService.Event.BOOKING_CONFIRMED,
        booking=booking
    )

    # email only once
    assert mock_email.call_count == 1

    # only one log
    assert NotificationLog.objects.filter(booking=booking).count() == 1


@patch("apps.notifications.services.notification_service.BookingEmailService.send_booking_reminder_check_in_email")
def test_booking_reminder_check_in_notification(mock_email, booking):

    NotificationLog.objects.all().delete()

    NotificationService.notify(
        NotificationService.Event.REMINDER_CHECKIN,
        booking=booking
    )

    log = NotificationLog.objects.get(booking=booking)

    # 1. email service called
    mock_email.assert_called_once_with(booking=booking)

    # 2. log created
    assert log.event_type == NotificationLog.EventType.REMINDER_CHECKIN
    assert log.sent_at is not None


@patch("apps.notifications.services.notification_service.BookingEmailService.send_booking_reminder_check_in_email")
def test_booking_reminder_check_in_notification_idempotency(mock_email, booking):

    NotificationService.notify(
        NotificationService.Event.REMINDER_CHECKIN,
        booking=booking
    )

    NotificationService.notify(
        NotificationService.Event.REMINDER_CHECKIN,
        booking=booking
    )

    # email only once
    assert mock_email.call_count == 1

    # only one log
    assert NotificationLog.objects.filter(booking=booking).count() == 1


def test_unknown_event_raises(booking):
    with pytest.raises(ValueError):
        NotificationService.notify("invalid_event", booking=booking)


@patch("apps.notifications.services.notification_service.BookingEmailService.send_refund_processed_email")
def test_refund_processed_notification(mock_email, refund_group):

    NotificationService.notify(
        NotificationService.Event.REFUND_PROCESSED,
        refund_group=refund_group
    )

    call_kwargs = mock_email.call_args.kwargs

    assert call_kwargs["refund_group"] == refund_group
    assert call_kwargs["booking"] == refund_group.booking

    log = NotificationLog.objects.get(booking=refund_group.booking)
    assert log.event_type == NotificationLog.EventType.REFUND_PROCESSED
