import pytest

from unittest.mock import patch

from apps.notifications.tasks.email_tasks import (
    send_booking_created_email_task,
    send_booking_confirmed_email_task,
    send_refund_processed_email_task,
    send_booking_reminders_check_in_email_task,
)


@pytest.mark.django_db
class TestNotificationTasks:

    @patch(
        "apps.notifications.tasks.email_tasks.booking_created_email_job"
    )
    def test_send_booking_created_email_task(
        self,
        mock_job,
    ):
        send_booking_created_email_task(booking_id=1)

        mock_job.assert_called_once_with(booking_id=1)

    @patch(
        "apps.notifications.tasks.email_tasks.booking_confirmed_email_job"
    )
    def test_send_booking_confirmed_email_task(
        self,
        mock_job,
    ):
        send_booking_confirmed_email_task(booking_id=1)

        mock_job.assert_called_once_with(booking_id=1)

    @patch(
        "apps.notifications.tasks.email_tasks.refund_processed_email_job"
    )
    def test_send_refund_processed_email_task(
        self,
        mock_job,
    ):
        send_refund_processed_email_task(refund_group_id=1)

        mock_job.assert_called_once_with(refund_group_id=1)

    @patch(
        "apps.notifications.tasks.email_tasks.booking_reminders_check_in_job"
    )
    def test_send_booking_reminders_check_in_email_task(
        self,
        mock_job,
    ):
        mock_job.return_value = {
            "success_count": 2
        }

        result = send_booking_reminders_check_in_email_task()

        mock_job.assert_called_once()

        assert result == {
            "success_count": 2
        }
