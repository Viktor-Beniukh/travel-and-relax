from unittest.mock import patch, MagicMock

from apps.notifications.services.email_service import BookingEmailService


@patch("apps.notifications.services.email_service.EmailMultiAlternatives")
@patch("apps.notifications.services.email_service.render_to_string")
def test_send_booking_created_email(mock_render, mock_email_class, booking):

    mock_render.return_value = "rendered"

    mock_email = MagicMock()
    mock_email_class.return_value = mock_email

    BookingEmailService.send_booking_created_email(booking=booking)

    # 1. checking render
    assert mock_render.call_count == 2

    # 2. checking email creation
    mock_email_class.assert_called_once()

    # 3. checking send
    mock_email.send.assert_called_once()


@patch("apps.notifications.services.email_service.EmailMultiAlternatives")
@patch("apps.notifications.services.email_service.render_to_string")
def test_send_booking_confirmed_email(mock_render, mock_email_class, booking):

    mock_render.return_value = "rendered"

    mock_email = MagicMock()
    mock_email_class.return_value = mock_email

    BookingEmailService.send_booking_confirmed_email(booking=booking)

    # 1. checking render
    assert mock_render.call_count == 2

    # 2. checking email creation
    mock_email_class.assert_called_once()

    # 3. checking send
    mock_email.send.assert_called_once()


@patch("apps.notifications.services.email_service.EmailMultiAlternatives")
@patch("apps.notifications.services.email_service.render_to_string")
def test_send_booking_reminder_check_in_email(mock_render, mock_email_class, booking):

    mock_render.return_value = "rendered"

    mock_email = MagicMock()
    mock_email_class.return_value = mock_email

    BookingEmailService.send_booking_reminder_check_in_email(booking=booking)

    # 1. checking render
    assert mock_render.call_count == 2

    # 2. checking email creation
    mock_email_class.assert_called_once()

    # 3. checking send
    mock_email.send.assert_called_once()


@patch("apps.notifications.services.email_service.EmailMultiAlternatives")
@patch("apps.notifications.services.email_service.render_to_string")
def test_send_refund_processed_email(mock_render, mock_email_class, refund_group):

    mock_render.return_value = "rendered"

    mock_email = MagicMock()
    mock_email_class.return_value = mock_email

    BookingEmailService.send_refund_processed_email(refund_group=refund_group)

    # 1. checking render
    assert mock_render.call_count == 2

    # 2. checking email creation
    mock_email_class.assert_called_once()

    # 3. checking send
    mock_email.send.assert_called_once()
