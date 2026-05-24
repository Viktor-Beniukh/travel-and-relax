from apps.booking.models import Booking
from apps.payments.models import RefundGroup, Refund


def update_refund_group(group):

    refunds = list(group.refunds.all())

    if not refunds:
        group.status = RefundGroup.Status.PROCESSING

    elif any(r.status == Refund.Status.FAILED for r in refunds):
        group.status = RefundGroup.Status.FAILED

    elif all(r.status == Refund.Status.SUCCEEDED for r in refunds):
        group.status = RefundGroup.Status.SUCCEEDED

    else:
        group.status = RefundGroup.Status.PROCESSING

    group.save(update_fields=["status", "updated_at"])

    booking = group.booking

    if group.status == RefundGroup.Status.SUCCEEDED:
        booking.payment_status = Booking.PaymentStatus.REFUNDED

    elif group.status == RefundGroup.Status.FAILED:
        booking.payment_status = Booking.PaymentStatus.PAID

    booking.save(update_fields=["payment_status", "updated_at"])

    return group.status
