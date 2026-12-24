"""Shared fixtures: synthetic data and fresh, isolated test objects."""
import json
from pathlib import Path

import pytest

from kaspi_mock.orders import FakePaymentGateway, OrderService
from kaspi_mock.redplus import RedPlusAccount

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "synthetic_data.json"


@pytest.fixture(scope="session")
def synthetic_data() -> dict:
    """Load synthetic test data once per run (read-only)."""
    with DATA_FILE.open(encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def new_client_account(synthetic_data) -> RedPlusAccount:
    """A fresh Red+ account for every test: the limit is reset automatically."""
    return RedPlusAccount(limit=synthetic_data["limit_boundaries"]["new_client_limit"])


@pytest.fixture
def order_service() -> OrderService:
    """Order service with an empty in-memory payment gateway."""
    return OrderService(FakePaymentGateway())
