"""Split each expense into per-person shares and net everyone's balance, in paise.

The rules live in SPEC.md: an expense is divided into whole rupees, and each leftover rupee goes
to the participant who has received the fewest leftover rupees on earlier expenses.
"""

from collections import Counter
from decimal import Decimal

PAISE_PER_RUPEE = 100


def to_paise(amount: str | Decimal) -> int:
    return int(Decimal(str(amount)) * PAISE_PER_RUPEE)


def format_paise(paise: int) -> str:
    rupees, remainder = divmod(paise, PAISE_PER_RUPEE)
    return f"{rupees}.{remainder:02d}"


def _fewest_rupees_first(participants: list[str], rupee_counts: Counter[str]) -> list[int]:
    """Indexes of the participants, fewest leftover rupees first, ties to the earlier name."""
    return sorted(range(len(participants)), key=lambda i: (rupee_counts[participants[i]], i))


def split_expense(total: int, participants: list[str], rupee_counts: Counter[str]) -> list[int]:
    """Return each participant's share of `total` paise and record who got a leftover rupee.

    Paise below one rupee stay with the earliest name and do not count as a leftover rupee.
    """
    rupees, paise = divmod(total, PAISE_PER_RUPEE)
    base, leftover_rupees = divmod(rupees, len(participants))
    shares = [base * PAISE_PER_RUPEE] * len(participants)
    for index in _fewest_rupees_first(participants, rupee_counts)[:leftover_rupees]:
        shares[index] += PAISE_PER_RUPEE
        rupee_counts[participants[index]] += 1
    shares[0] += paise
    return shares


def net_balances(expenses: list[dict], group: list[str]) -> Counter[str]:
    """Net paise per person over all expenses in order: positive is owed money, negative owes."""
    balances: Counter[str] = Counter()
    rupee_counts: Counter[str] = Counter()
    for expense in expenses:
        participants = expense["participants"] or group
        total = to_paise(expense["amount"])
        balances[expense["payer"]] += total
        shares = split_expense(total, participants, rupee_counts)
        for person, share in zip(participants, shares, strict=True):
            balances[person] -= share
    return balances
