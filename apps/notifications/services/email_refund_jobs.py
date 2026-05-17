import logging

from apps.notifications.services.notification_service import NotificationService
from apps.payments.models import RefundGroup

logger = logging.getLogger(__name__)


def refund_processed_email_job(refund_group_id: int):
    try:
        refund_group = RefundGroup.objects.select_related(
            "created_by",
            "booking",
            "booking__room",
            "booking__room__hotel",
        ).get(id=refund_group_id)

        NotificationService.notify(
            event=NotificationService.Event.REFUND_PROCESSED,
            refund_group=refund_group
        )

        logger.info(
            f"Refund processed email sent for booking {refund_group.booking.id}"
        )

    except RefundGroup.DoesNotExist:
        logger.warning(
            f"Refund Group {refund_group_id} does not exist"
        )

    except Exception as e:
        logger.exception(
            f"Error sending refund processed email: {e}"
        )
        raise
