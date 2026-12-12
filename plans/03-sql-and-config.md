# Step 3: SQL safety and config cleanup (todo)

1. `app/db.py`: replace every f-string query with `?` parameters. Today `O'Brien` breaks the INSERT (500), which violates SPEC ("names are stored as given").
2. Reuse one connection per operation and close it (currently a new one is leaked per call).
3. One DB path: `db.get_conn()` should call `config.database_path()`. Pick one env var (`SPLITBILL_DB`); drop `DB_PATH`.
4. One currency env var: `notifications.py` should use `config.currency_label()` (`SPLITBILL_CURRENCY`), not `CURRENCY`.
5. `currency_utils.as_money`: always return a string; update callers.

Tests: group and expense with `O'Brien`; summary endpoint output; DB path env var.
