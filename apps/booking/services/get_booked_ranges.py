def get_booked_ranges(room):
    booked_ranges = [
        {
            "check_in": booking.check_in.strftime("%Y-%m-%d"),
            "check_out": booking.check_out.strftime("%Y-%m-%d"),
        }
        for booking in room.bookings.filter(status__in=["pending", "confirmed"])
    ]

    return booked_ranges
