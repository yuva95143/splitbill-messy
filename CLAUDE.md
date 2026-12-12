# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

SplitBill is a deliberately messy FastAPI + SQLite starter for a workshop; participants repair it using SPEC.md as the contract. The `smartdevs` branch adds the running-ledger rules (leftover rupees follow a per-person count) on top of the starter; SPEC.md on that branch is the source of truth, so re-read it before changing split or settlement logic. [SPEC.md](SPEC.md) is the source of truth for behavior; README.md, STARTER.md and COMMANDS.md cover participant setup and submission.

Scoring (done externally on the pushed fork's default branch): 45 coverage of `app/` by your own tests (≤40% = 0), 30 hidden contract checks from SPEC.md, 25 style/shape (long lines, long or tangled functions). Keep functions short and simple.

## Commands

```bash
pip install -r requirements.txt     # Python >=3.11
python -m app.demo                  # prints the dinner settlement (on Windows set PYTHONUTF8=1 for the ₹ sign)
pytest                              # all tests (pythonpath is "." so `import app` works)
pytest tests/test_expenses.py::test_stores_an_expense   # single test
ruff check .                        # config in pyproject: line-length 120, rule F only
pytest --cov=app --cov-report=term-missing   # needs pytest-cov (not in requirements.txt)

`plans/` holds the step-by-step fix plan and status.
```

Tests use `TestClient(create_app())` and point `SPLITBILL_DB` at a `tmp_path` file via `monkeypatch.setenv`. There is no module-level app object; use `app.main.create_app()`.

## Architecture

- `app/main.py` — `create_app()` mounts `routes_groups` and `routes_expenses` routers.
- `app/routes_*.py` — handlers wrapped in `@swallow` (`app/exceptions.py`), which maps `NotFound` → 404 and `InvalidInput` → 400 (both in `app/exceptions.py`; raise these, not bare `LookupError`/`ValueError`); anything else is logged and returns 500. Validation lives in route helpers (`_check_expense`, `_require_group`) built on `app/validation.py` (`clean_name`, `clean_people`). Expense routes also serve `/settlement` and `/summary`.
- `app/db.py` — raw sqlite3 with parameterized queries; each operation uses the `connection()` context manager (commit, then close). The DB path comes from `config.database_path()` (`SPLITBILL_DB`, falling back to legacy `DB_PATH`; currency uses `SPLITBILL_CURRENCY`, falling back to `CURRENCY`). Tables: groups, members, expenses, expense_shares, each with a `position` column preserving participant order (order matters for leftover-rupee allocation).
- `app/ledger.py` — the SPEC's split rules, in integer paise. `split_expense` divides one expense into whole rupees; each leftover rupee goes, one each, to the participants with the fewest leftover rupees on earlier expenses (ties to the earlier name in that expense's list). Paise under ₹1 stay with the first name and never count. `net_balances` runs every expense in recorded order and returns net paise per person.
- `app/settlement_engine.py` — `settle` walks debtors then creditors in the group's order and pays the smaller remaining amount each time, returning `{from, to, amount}` with amounts as `"NN.00"` strings.
- `app/currency_utils.py` — `parse_amount` returns a `Decimal` (positive, ≤2 decimals, ≤ ₹1,000,000,000) or raises `InvalidInput`.
- `app/notifications.py` — `format_summary`.

## Other files

- `seed_data.py` at the root and `app/demo.py` are the sample-data/demo entry points.
- `scripts/parse_issue.py` and `.github/workflows/submit.yml` forward "Score my fork" issues to the external checker; `starter.yml` just runs `pytest`.
- `onboarding/` holds the workshop deck (`deck.md` source, `index.html` viewer).
