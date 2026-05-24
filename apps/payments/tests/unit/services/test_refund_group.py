import pytest

from apps.payments.models import Refund, RefundGroup
from apps.payments.services.refunds.refund_group_service import update_refund_group


def test_empty_refund_group_stays_processing(refund_group):

    refund_group.refunds.all().delete()

    status = update_refund_group(refund_group)

    refund_group.refresh_from_db()

    assert status == RefundGroup.Status.PROCESSING
    assert refund_group.status == RefundGroup.Status.PROCESSING


def test_all_refunds_succeeded(refund_group, refund_factory, payment):

    refund_factory(
        booking=refund_group.booking,
        payment=payment,
        group=refund_group,
        status=Refund.Status.SUCCEEDED
    )
    refund_factory(
        booking=refund_group.booking,
        payment=payment,
        group=refund_group,
        status=Refund.Status.SUCCEEDED
    )

    status = update_refund_group(refund_group)

    refund_group.refresh_from_db()
    refund_group.booking.refresh_from_db()

    assert status == RefundGroup.Status.SUCCEEDED
    assert refund_group.status == RefundGroup.Status.SUCCEEDED
    assert refund_group.booking.payment_status == "refunded"


def test_any_failed_refund_fails_group(refund_group, refund_factory, payment):

    refund_factory(
        booking=refund_group.booking,
        payment=payment,
        group=refund_group,
        status=Refund.Status.SUCCEEDED
    )
    refund_factory(
        booking=refund_group.booking,
        payment=payment,
        group=refund_group,
        status=Refund.Status.FAILED
    )

    status = update_refund_group(refund_group)

    refund_group.refresh_from_db()
    refund_group.booking.refresh_from_db()

    assert status == RefundGroup.Status.FAILED
    assert refund_group.status == RefundGroup.Status.FAILED
    assert refund_group.booking.payment_status == "paid"


def test_mixed_refunds_processing(refund_group, refund_factory, payment):

    refund_factory(
        booking=refund_group.booking,
        payment=payment,
        group=refund_group,
        status=Refund.Status.SUCCEEDED
    )
    refund_factory(
        booking=refund_group.booking,
        payment=payment,
        group=refund_group,
        status=Refund.Status.PENDING
    )

    status = update_refund_group(refund_group)

    refund_group.refresh_from_db()

    assert status == RefundGroup.Status.PROCESSING
    assert refund_group.status == RefundGroup.Status.PROCESSING


def test_idempotency(refund_group, refund_factory, payment):

    refund_factory(
        booking=refund_group.booking,
        payment=payment,
        group=refund_group,
        status=Refund.Status.SUCCEEDED
    )

    status1 = update_refund_group(refund_group)
    status2 = update_refund_group(refund_group)

    assert status1 == status2
