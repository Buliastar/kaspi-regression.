"""Order creation with an idempotency key (REQ-04).

A retry with the same request_id must return the existing order and must not
create a second payment.
"""
from dataclasses import dataclass
import itertools


@dataclass(frozen=True)
class Order:
    order_id: int
    request_id: str
    amount: int


class FakePaymentGateway:
    """In-memory stand-in for the payment service; records every charge."""

    def __init__(self):
        self.charges: list[tuple[int, int]] = []

    def charge(self, order_id: int, amount: int) -> None:
        self.charges.append((order_id, amount))


class OrderService:
    def __init__(self, gateway: FakePaymentGateway):
        self.gateway = gateway
        self._by_request: dict[str, Order] = {}
        self._ids = itertools.count(1)

    def confirm(self, request_id: str, amount: int) -> Order:
        if request_id in self._by_request:          # retry or double tap
            return self._by_request[request_id]
        order = Order(next(self._ids), request_id, amount)
        self._by_request[request_id] = order
        self.gateway.charge(order.order_id, amount)
        return order

    @property
    def orders(self) -> list[Order]:
        return list(self._by_request.values())
