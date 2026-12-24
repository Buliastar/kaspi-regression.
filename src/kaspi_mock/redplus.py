"""Kaspi Red+ personal limit (REQ-03, assumption A5)."""


class LimitExceeded(Exception):
    """Raised when a purchase is above the available limit."""


class RedPlusAccount:
    def __init__(self, limit: int):
        self.limit = limit
        self._purchases: dict[str, dict] = {}

    @property
    def available(self) -> int:
        used = sum(p["amount"] for p in self._purchases.values() if p["repaid"] < p["amount"])
        return self.limit - used

    def purchase(self, purchase_id: str, amount: int) -> None:
        if amount > self.available:
            raise LimitExceeded("Amount exceeds available limit")
        self._purchases[purchase_id] = {"amount": amount, "repaid": 0}

    def repay(self, purchase_id: str, amount: int) -> None:
        """Limit is restored only when a purchase is fully repaid."""
        self._purchases[purchase_id]["repaid"] += amount
