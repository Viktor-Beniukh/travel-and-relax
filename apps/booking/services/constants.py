ACTIVE_STATUSES = ("pending", "confirmed")

CALENDAR_DAYS = 14

ALLOWED_TRANSITIONS = {
    "pending": ["confirmed", "cancelled"],
    "confirmed": ["active", "completed", "cancelled"],
    "active": ["completed", "cancelled"],
    "cancelled": [],
    "completed": [],
}
