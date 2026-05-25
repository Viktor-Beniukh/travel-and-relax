import pytest

from decimal import Decimal

from unittest.mock import Mock, patch

from apps.destinations.admin import RoomAdmin
from apps.destinations.models import Room


@pytest.mark.django_db
def test_preview_price_without_discount(
    rf, admin_user, room
):
    admin = RoomAdmin(Room, Mock())

    mock_result = Mock(total=room.price_per_night)

    with patch(
        "apps.destinations.admin.PricingService"
    ) as mock_service:
        mock_service.return_value.calculate.return_value = mock_result

        result = admin.preview_price(room)

    assert str(room.price_per_night) in str(result)


@pytest.mark.django_db
def test_preview_price_with_discount(room):
    admin = RoomAdmin(Room, Mock())

    mock_result = Mock(total=Decimal("80"))

    with patch(
        "apps.destinations.admin.PricingService"
    ) as mock_service:
        mock_service.return_value.calculate.return_value = mock_result

        result = admin.preview_price(room)

    assert "line-through" in result
    assert "80" in result
