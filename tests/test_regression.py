"""Four regression checks selected from Assignment 3 (TC-01, TC-06, TC-08, TC-12)."""
from datetime import datetime

import pytest

from kaspi_mock.instalment import InstalmentRejected, build_schedule, create_instalment
from kaspi_mock.redplus import LimitExceeded


# TC-01 | REQ-01 | R2 | unit
@pytest.mark.parametrize("case_id", ["TC-01", "TC-02", "TC-03"])
def test_tc01_schedule_total_equals_amount(synthetic_data, case_id):
    case = next(c for c in synthetic_data["schedules"] if c["id"] == case_id)
    schedule = build_schedule(case["amount"], case["term"])
    assert schedule.monthly == case["monthly"], f"{case_id}: wrong monthly payment"
    assert schedule.last == case["last"], f"{case_id}: wrong last payment"
    assert schedule.total == case["amount"], f"{case_id}: overpayment {schedule.total - case['amount']} KZT"


# TC-06 (+TC-05) | REQ-02 | R2 | unit, BVA on promotion dates
PROMO_POINTS = ["10 Dec 23:59 (outside)", "11 Dec 00:00 (first minute)",
                "31 Dec 23:59 (last minute)", "1 Jan 00:00 (outside)"]


@pytest.mark.parametrize("label", PROMO_POINTS)
def test_tc06_24_months_only_inside_promotion(synthetic_data, label):
    point = next(p for p in synthetic_data["promo_times"] if p["label"] == label)
    req = synthetic_data["promo_request"]
    order_time = datetime.fromisoformat(point["time"])
    if point["eligible"]:
        schedule = create_instalment(req["amount"], req["term"], order_time, req["limit"])
        assert schedule.term == 24, f"{label}: 24 months must be offered"
    else:
        with pytest.raises(InstalmentRejected, match="Promotion is not active"):
            create_instalment(req["amount"], req["term"], order_time, req["limit"])


# TC-08 | REQ-03 | R3 | integration (limit service), BVA -1 / = / +1
@pytest.mark.parametrize("idx", [0, 1, 2], ids=["99999-accepted", "100000-accepted", "100001-rejected"])
def test_tc08_redplus_limit_boundary(synthetic_data, new_client_account, idx):
    case = synthetic_data["limit_boundaries"]["cases"][idx]
    if case["accepted"]:
        new_client_account.purchase("p1", case["amount"])
    else:
        with pytest.raises(LimitExceeded):
            new_client_account.purchase("p1", case["amount"])
    assert new_client_account.available == case["left"]


# TC-12 (+TC-11) | REQ-04 | R1 | integration (order + payment), negative: retry
def test_tc12_retry_with_same_request_id_creates_one_payment(synthetic_data, order_service):
    data = synthetic_data["order"]
    first = order_service.confirm(data["request_id"], data["amount"])
    retry = order_service.confirm(data["request_id"], data["amount"])   # lost connection, then retry
    assert retry.order_id == first.order_id
    assert len(order_service.orders) == 1
    assert order_service.gateway.charges == [(first.order_id, data["amount"])]
