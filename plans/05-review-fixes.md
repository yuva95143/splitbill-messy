# Step 5: code-review fixes (done)

From `/code-review` on `code-changes`:
1. `swallow` caught all `LookupError`/`ValueError`, hiding server bugs as 404/400. Now only `NotFound` and `InvalidInput` (`app/exceptions.py`) map to client errors; everything else is logged and a 500.
2. Restored legacy env fallbacks: `DB_PATH` for the database, `CURRENCY` for the label (new `SPLITBILL_*` names win).
3. Fractional totals (e.g. 100.50) are split in paise, whole-rupee totals in rupees; documented by tests in `tests/test_settlement.py`.
4. `parse_amount` now uses `Decimal`, rejects values over 1,000,000,000 (so `1e300` is refused) and more than 2 decimals.
5. Non-dict bodies: left as is (FastAPI returns 422).
