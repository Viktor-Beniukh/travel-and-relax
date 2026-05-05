from dataclasses import dataclass
from decimal import Decimal


@dataclass
class PriceBreakdown:
    base: Decimal
    multiplier: Decimal
    discount: Decimal
    total: Decimal
