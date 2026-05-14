ACTIVE_STATUSES = ("pending", "confirmed")

CALENDAR_DAYS = 14

ALLOWED_TRANSITIONS = {
    "pending": ["confirmed", "cancelled", "expired"],
    "confirmed": ["active", "cancelled"],
    "active": ["completed", "cancelled", "expired"],
    "expired": [],
    "cancelled": [],
    "completed": [],
}
