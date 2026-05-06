from apps.booking.services.constants import ALLOWED_TRANSITIONS


def can_transition(old_status, new_status):
    return new_status in ALLOWED_TRANSITIONS.get(old_status, [])
