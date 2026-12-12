# Fix plan: overview

Goal: make the service follow [SPEC.md](../SPEC.md). Work on branch `code-changes`, one commit per step.

| # | Step | Status | File |
|---|------|--------|------|
| 1 | Settlement math (whole rupees, leftovers to earlier names) | done | [01-settlement.md](01-settlement.md) |
| 2 | Validation and HTTP status codes | done | [02-validation.md](02-validation.md) |
| 3 | SQL safety and config cleanup | done | [03-sql-and-config.md](03-sql-and-config.md) |
| 4 | Tests, coverage and code shape | done | [04-tests-and-shape.md](04-tests-and-shape.md) |
| 5 | Code-review fixes | done | [05-review-fixes.md](05-review-fixes.md) |

Score (external): 45 own-test coverage of `app/` (<=40% = 0), 30 hidden SPEC checks, 25 shape (line length 120, short simple functions).

Run: `pytest` (set `PYTHONUTF8=1` for `python -m app.demo` on Windows).
Push only when ready: `git push -u origin code-changes`; the checker scores the default branch, so merge to `main` before submitting.
