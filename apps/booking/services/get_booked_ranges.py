from apps.booking.services.constants import ACTIVE_STATUSES


def get_booked_ranges(room, as_json=False):
    bookings = (
        room.bookings
        .filter(status__in=ACTIVE_STATUSES)
        .order_by("check_in", "id")
    )

    ranges = [
        {
            "check_in": booking.check_in,
            "check_out": booking.check_out,
        }
        for booking in bookings
    ]

    if as_json:
        return [
            {
                "check_in": range_["check_in"].strftime("%Y-%m-%d"),
                "check_out": range_["check_out"].strftime("%Y-%m-%d"),
            }
            for range_ in ranges
        ]

    return ranges
