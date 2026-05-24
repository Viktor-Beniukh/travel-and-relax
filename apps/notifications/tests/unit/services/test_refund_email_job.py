import pytest

from unittest.mock import patch

from apps.notifications.services.email_refund_jobs import (
    refund_processed_email_job
)
from apps.notifications.services.notification_service import (
    NotificationService
)


@pytest.mark.django_db
class TestRefundProcessedEmailJob:

    @patch(
        "apps.notifications.services.email_refund_jobs.NotificationService.notify"
    )
    def test_refund_processed_email_sent(
        self,
        mock_notify,
        refund_group,
    ):
        refund_processed_email_job(refund_group.id)

        mock_notify.assert_called_once_with(
            event=NotificationService.Event.REFUND_PROCESSED,
            refund_group=refund_group,
        )

    @patch(
        "apps.notifications.services.email_refund_jobs.logger.warning"
    )
    def test_refund_group_not_found(
        self,
        mock_warning,
    ):
        refund_processed_email_job(refund_group_id=999)

        mock_warning.assert_called_once()

    @patch(
        "apps.notifications.services.email_refund_jobs.NotificationService.notify"
    )
    def test_notify_exception_raised(
        self,
        mock_notify,
        refund_group,
    ):
        mock_notify.side_effect = Exception("email error")

        with pytest.raises(Exception, match="email error"):
            refund_processed_email_job(refund_group.id)
