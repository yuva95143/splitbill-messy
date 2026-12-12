# Step 4: tests, coverage and shape (done)

Result: 36 tests, 99% coverage of `app/` (`pytest --cov=app --cov-report=term-missing`; `pytest-cov`, `ruff`, `radon` are installed locally only, not in requirements.txt). No line over 120 chars; worst function complexity is B (7).

Changes:
- New `app/validation.py` (`clean_name`, `clean_people`) shared by group and expense validation; `_check_expense` went from C (14) to small helpers.
- Dropped the unreachable non-dict body checks (FastAPI already returns 422) and the unused `transfer_payload`.
- Tests added in `tests/test_misc.py` for the 500 path, the demo, duplicates and bad descriptions.

Remaining: run `/code-review`, merge `code-changes` into `main`, push, and submit the fork link to the checker.
