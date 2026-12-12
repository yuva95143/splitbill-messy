# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

SplitBill is a deliberately messy FastAPI + SQLite starter for a workshop. The settlement logic is intentionally wrong, and participants repair it using SPEC.md as the contract. [SPEC.md](SPEC.md) is the source of truth for behavior; README.md, STARTER.md and COMMANDS.md cover participant setup and submission.

Scoring (done externally on the pushed fork's default branch): 45 coverage of `app/` by your own tests (≤40% = 0), 30 hidden contract checks from SPEC.md, 25 style/shape (long lines, long or tangled functions). Keep functions short and simple.

## Commands

```bash
pip install -r requirements.txt     # Python >=3.11
python -m app.demo                  # prints the dinner settlement (on Windows set PYTHONUTF8=1 for the ₹ sign)
pytest                              # all tests (pythonpath is "." so `import app` works)
pytest tests/test_expenses.py::test_stores_an_expense   # single test
ruff check .                        # config in pyproject: line-length 120, rule F only
```

Tests use `TestClient(create_app())` and point `SPLITBILL_DB` at a `tmp_path` file via `monkeypatch.setenv`. There is no module-level app object; use `app.main.create_app()`.

## Architecture

- `app/main.py` — `create_app()` mounts `routes_groups` and `routes_expenses` routers.
- `app/routes_*.py` — handlers wrapped in `@swallow` (`app/exceptions.py`), which catches every exception and returns a 500 (so missing groups and bad input currently give 500, not 404/400/422; fixing this is step 2). Validation lives in route helpers like `_check_expense`. Expense routes also serve `/settlement` and `/summary`.
- `app/db.py` — raw sqlite3; a new connection per call, tables created in `get_conn()`. Tables: groups, members, expenses, expense_shares, each with a `position` column preserving participant order (order matters for leftover-rupee allocation). Queries are built with f-strings (SQL-injection-prone; names like `O'Brien` must survive).
- `app/settlement_engine.py` — integer-paise math: `split_shares` divides in whole rupees with leftover ₹1 going to earlier names; `settle` greedily matches debtors to creditors and returns amounts as `"NN.00"` strings.
- `app/currency_utils.py` — `as_money` returns a string or a float depending on input type; callers must cope.
- `app/notifications.py` — `format_summary`.

## Known messiness to be aware of

- DB path is resolved in two places with different env vars: `config.database_path()` (`SPLITBILL_DB`) vs `db.get_conn()` (`SPLITBILL_DB`, falling back to `DB_PATH`). Currency label is read from `SPLITBILL_CURRENCY` in `config.py` but `CURRENCY` in `notifications.py`.
- `seed_data.py` at the root and `app/demo.py` are the sample-data/demo entry points.
- `scripts/parse_issue.py` and `.github/workflows/submit.yml` forward "Score my fork" issues to the external checker; `starter.yml` just runs `pytest`.
- `onboarding/` holds the workshop deck (`deck.md` source, `index.html` viewer).
