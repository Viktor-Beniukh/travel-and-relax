from apps.booking.services.constants import ACTIVE_STATUSES


def is_room_available(room, check_in, check_out, exclude_booking_id=None):
    qs = room.bookings.filter(
        status__in=ACTIVE_STATUSES,
        check_in__lt=check_out,
        check_out__gt=check_in,
    )

    if exclude_booking_id:
        qs = qs.exclude(pk=exclude_booking_id)

    return not qs.exists()
