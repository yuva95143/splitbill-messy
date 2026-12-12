# Step 4: tests, coverage and shape (todo)

Coverage (45 pts): `pytest --cov=app` needs `pytest-cov` (not in requirements; install locally only). Aim for every module in `app/` exercised, including `notifications.py`, `seed_data.py`-style paths and the `/summary` route.

Shape (25 pts):
- No line over 120 chars.
- Split long or branchy functions: `_check_expense`, `_require_name`, `settle` into small helpers.
- Remove dead code and the unused `transfer_payload` or use it in `settle`.

Final check: run `/code-review`, then `pytest`, then merge `code-changes` into `main` and push for scoring.
