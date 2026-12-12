# Step 1: settlement math (done)

Problem: floats and `round(amount / n, 2)` gave Dev and Rhea 33.33 each instead of 34.00 and 33.00.

Fix in `app/settlement_engine.py`:
- Work in integer paise (`Decimal`, no floats).
- `split_shares(total, count)`: divide in whole rupees, first `extra` people get +1 rupee.
- Payer is credited the full amount, then debited their own share, so paying only for yourself nets to zero and makes no transfer.
- Amounts come out as `"NN.00"` strings.

Tests: `tests/test_settlement.py`.
