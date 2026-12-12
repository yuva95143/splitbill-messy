# Step 6: smartdevs ledger (done)

Branch `smartdevs` (from upstream) added `app/ledger.py` and new SPEC rules: leftover rupees go to whoever has received the fewest so far, paise under 1 rupee never count, and the settlement walks debtors and creditors in group order.

Its ledger failed 4 of its own 7 tests and 3 SPEC examples (second dinner, paise example, Kabir example). It rounded paise up into the leftover count and sorted by amount instead of group order.

Done:
- Merged the fixes from `main` (validation, status codes, parameterized SQL, config, coverage, ruff at 100 columns).
- Rewrote `app/ledger.py` and `app/settlement_engine.py` to the SPEC: per-person rupee counts, paise stay with the first name, group-order walk. Both are small, typed and fully covered.
- `tests/test_settlement.py` now runs every worked example in SPEC.md; `tests/test_weekend.py` (from upstream) passes unchanged.
