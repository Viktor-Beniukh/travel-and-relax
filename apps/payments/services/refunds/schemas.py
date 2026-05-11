from decimal import Decimal
from dataclasses import dataclass

from apps.payments.models import Payment


@dataclass
class RefundCalculationResult:
    refund_amount: Decimal
    non_refundable_amount: Decimal
    reason: str
    payments: list[Payment]
    metadata: dict
