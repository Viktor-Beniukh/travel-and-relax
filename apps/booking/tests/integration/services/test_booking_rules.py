import pytest

from datetime import timedelta

from unittest.mock import patch

from apps.booking.rules.rules import RULES
from apps.booking.rules.engine import BookingRuleEngine
from apps.booking.models import Booking
from django.utils import timezone


@pytest.mark.django_db
class TestBookingRuleEngine:
    @patch(
        "apps.booking.rules.engine.BookingService.change_status"
    )
    def test_changes_status_when_rule_matches(
        self,
        mock_change_status,
        booking_factory,
        room
    ):
        booking = booking_factory(
            room=room,
            status=Booking.Status.CONFIRMED,
        )

        booking.check_in = timezone.now().date()
        booking.check_out = timezone.now().date() + timedelta(days=2)
        booking.save()

        engine = BookingRuleEngine(RULES)

        result = engine.run([booking])

        mock_change_status.assert_called_once()

        assert result["processed"] == 1
        assert result["updated"] == 1
        assert result["skipped_count"] == 0
