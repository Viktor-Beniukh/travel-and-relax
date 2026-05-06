ACTIVE_STATUSES = ("pending", "confirmed")

CALENDAR_DAYS = 14

ALLOWED_TRANSITIONS = {
    "pending": ["confirmed", "cancelled"],
    "confirmed": ["completed", "cancelled"],
    "cancelled": [],
    "completed": [],
}
