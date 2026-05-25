import pytest

from unittest.mock import patch

from apps.booking.models import Booking
from apps.booking.services.booking_service import BookingService


@pytest.mark.django_db
def test_change_status_to_cancelled_sets_timestamp(booking):
    booking.status = Booking.Status.CONFIRMED

    with (
        patch.object(
            booking,
            "can_user_cancel",
            return_value=True
        ),
        patch(
            "apps.booking.services.booking_service.RefundExecutionService.execute"
        )
    ):
        BookingService.change_status(
            booking=booking,
            new_status=Booking.Status.CANCELLED
        )

    booking.refresh_from_db()

    assert booking.cancelled_at is not None


def test_final_status_cannot_be_changed(booking):
    booking.status = Booking.Status.COMPLETED

    with pytest.raises(ValueError):
        BookingService.change_status(
            booking=booking,
            new_status=Booking.Status.CANCELLED
        )


def test_invalid_status_transition(booking):
    with patch(
        "apps.booking.services.booking_service.can_transition",
        return_value=False
    ):
        with pytest.raises(ValueError):
            BookingService.change_status(
                booking=booking,
                new_status=Booking.Status.COMPLETED
            )


def test_on_completed_sets_review_opened_at(booking):
    BookingService.on_completed(
        booking=booking,
    )

    booking.refresh_from_db()

    assert booking.review_opened_at is not None


def test_refund_execution_called_on_cancelled(booking):
    booking.status = Booking.Status.CONFIRMED

    with patch(
        "apps.booking.services.booking_service.RefundExecutionService.execute"
    ) as mock_execute:

        BookingService._handle_cancel(
            booking=booking,
            old_status=Booking.Status.CONFIRMED,
            by_system=True,
            changed_by=None
        )

    mock_execute.assert_called_once()

