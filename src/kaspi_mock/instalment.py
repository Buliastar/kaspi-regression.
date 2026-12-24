"""0-0-24 instalment rules (REQ-01, REQ-02).

Assumptions from Assignment 3:
A1 monthly = amount / term rounded up to 1 tenge; last payment absorbs the difference.
A2 24 months only from 11 Dec 00:00 to 31 Dec 23:59, Almaty time (UTC+5).
A3 approved amount 3 000 - 2 200 000 tenge.
A4 allowed terms 3, 6, 12, 24.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import math

ALMATY = timezone(timedelta(hours=5))
ALLOWED_TERMS = {3, 6, 12, 24}
MIN_AMOUNT = 3_000
MAX_AMOUNT = 2_200_000
PROMO_START = datetime(2026, 12, 11, 0, 0, tzinfo=ALMATY)
PROMO_END = datetime(2026, 12, 31, 23, 59, 59, tzinfo=ALMATY)


class InstalmentRejected(Exception):
    """Raised when an instalment request breaks a business rule."""


@dataclass(frozen=True)
class Schedule:
    monthly: int
    last: int
    term: int

    @property
    def payments(self) -> list[int]:
        return [self.monthly] * (self.term - 1) + [self.last]

    @property
    def total(self) -> int:
        return sum(self.payments)


def build_schedule(amount: int, term: int) -> Schedule:
    """REQ-01: monthly payment rounded up, last payment corrected (A1)."""
    monthly = amount // term   # CONTROLLED FAILURE: rounding changed to floor
    last = amount - monthly * (term - 1)
    return Schedule(monthly=monthly, last=last, term=term)


def create_instalment(amount: int, term: int, order_time: datetime, limit: int) -> Schedule:
    """REQ-02 / REQ-03 eligibility rule (branches B1-B6 from Assignment 3)."""
    if term not in ALLOWED_TERMS:                                    # D1
        raise InstalmentRejected("Invalid term")                     # B1
    in_promo = PROMO_START <= order_time <= PROMO_END
    if term == 24 and not in_promo:                                  # D2
        raise InstalmentRejected("Promotion is not active")          # B3
    if amount > limit:                                               # D3
        raise InstalmentRejected("Amount exceeds limit")             # B5
    return build_schedule(amount, term)                              # B6
