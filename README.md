# Kaspi.kz regression checks (Assignment 4)

Four automated regression checks for the 0-0-24 instalment update, selected from
Assignment 3 test cases TC-01, TC-06, TC-08 and TC-12.

> Educational mock only. `src/kaspi_mock` models documented business rules
> (assumptions A1–A5). It does not call the real Kaspi.kz app, APIs or accounts.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Requires Python 3.13 (tested with 3.13.18) and pytest 9.1.1.

## Run all four checks

```bash
pytest
```

With a JUnit report (as in CI):

```bash
pytest --junitxml=results/junit.xml
```

## Structure

| Path | Purpose |
|---|---|
| `src/kaspi_mock/` | Mock business rules: schedule, promo dates, Red+ limit, idempotent orders |
| `data/synthetic_data.json` | Synthetic valid, invalid and boundary values |
| `tests/conftest.py` | Fixtures: data loader, fresh Red+ account, order service |
| `tests/test_regression.py` | The four checks |
| `.github/workflows/regression.yml` | GitHub Actions workflow |
| `runs/` | Real local run logs: success, controlled failure, restored |
| `docs/diagrams/` | Draw.io files: test pyramid, CI pipeline, failure triage |
