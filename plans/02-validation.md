# Step 2: validation and status codes (done)

Problem: `@swallow` turned every exception into a 500, so SPEC's 404/400/422 never happened. `to_float` also let `nan`, `inf`, `None` through.

Fix:
- `app/exceptions.py`: `LookupError` -> 404, `ValueError` -> 400, anything else -> 500.
- `app/currency_utils.py`: `parse_amount` accepts only positive, finite values with at most 2 decimals; every failure is `ValueError("amount")`.
- `app/routes_expenses.py` uses `parse_amount`.
- Already correct and now reachable: unknown payer/participant, blank group name, blank participant, omitted participants default to whole group.

Tests: `tests/test_validation.py`.
