import pytest

from unittest.mock import patch

from django.db import transaction

from apps.payments.models import Refund, RefundGroup
from apps.payments.services.payment_handler import handle_refund_updated


@pytest.mark.django_db
class TestHandleRefundUpdated:

    @pytest.fixture(autouse=True)
    def run_on_commit_eagerly(self):
        transaction.on_commit = lambda func: func()

    @patch(
        "apps.payments.services.payment_handler.send_refund_processed_email_task.delay"
    )
    @patch(
        "apps.payments.services.payment_handler.update_refund_group"
    )
    def test_handle_refund_succeeded(
            self,
            mock_update_group,
            mock_email_task,
            refund,
    ):
        mock_update_group.return_value = RefundGroup.Status.SUCCEEDED

        event = {
            "data": {
                "object": {
                    "id": refund.stripe_refund_id,
                    "status": "succeeded",
                }
            }
        }

        handle_refund_updated(event)

        refund.refresh_from_db()

        assert refund.status == Refund.Status.SUCCEEDED
        assert refund.succeeded_at is not None

        mock_update_group.assert_called_once_with(
            group=refund.refund_group
        )

        mock_email_task.assert_called_once_with(
            refund_group_id=refund.refund_group.id
        )

    @patch(
        "apps.payments.services.payment_handler.send_refund_processed_email_task.delay"
    )
    @patch(
        "apps.payments.services.payment_handler.update_refund_group"
    )
    def test_handle_refund_failed(
            self,
            mock_update_group,
            mock_email_task,
            refund,
    ):
        event = {
            "data": {
                "object": {
                    "id": refund.stripe_refund_id,
                    "status": "failed",
                    "failure_reason": "expired_card",
                }
            }
        }

        handle_refund_updated(event)

        refund.refresh_from_db()

        assert refund.status == Refund.Status.FAILED

        assert refund.failed_reason == "expired_card"

        mock_email_task.assert_not_called()

    @patch(
        "apps.payments.services.payment_handler.update_refund_group"
    )
    def test_handle_refund_already_failed(
            self,
            mock_update_group,
            refund,
    ):
        refund.status = Refund.Status.FAILED
        refund.save()

        event = {
            "data": {
                "object": {
                    "id": refund.stripe_refund_id,
                    "status": "succeeded",
                }
            }
        }

        handle_refund_updated(event)

        mock_update_group.assert_not_called()

    @patch(
        "apps.payments.services.payment_handler.update_refund_group"
    )
    def test_handle_refund_unknown_status(
            self,
            mock_update_group,
            refund,
    ):
        event = {
            "data": {
                "object": {
                    "id": refund.stripe_refund_id,
                    "status": "pending",
                }
            }
        }

        handle_refund_updated(event)

        refund.refresh_from_db()

        assert refund.status == Refund.Status.PENDING

        mock_update_group.assert_not_called()
