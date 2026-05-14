from dataclasses import dataclass
from datetime import date
from typing import Callable

from apps.booking.models import Booking


@dataclass
class Rule:
    name: str
    from_status: str
    to_status: str
    reason: str
    condition: Callable[[Booking, date], bool]
