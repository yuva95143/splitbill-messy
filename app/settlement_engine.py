"""Turn net balances into the transfers that settle a group."""

from collections import Counter

from app.ledger import format_paise, net_balances


def _in_group_order(balances: Counter[str], group: list[str], owed: bool) -> list[list]:
    """[name, paise] for everyone who is owed money (or owes it), in the group's order."""
    sign = 1 if owed else -1
    return [[name, sign * balances[name]] for name in group if sign * balances[name] > 0]


def settle(expenses: list[dict], group: list[str]) -> list[dict[str, str]]:
    """Walk debtors and creditors in group order; each transfer is the smaller remaining amount."""
    balances = net_balances(expenses, group)
    debtors = _in_group_order(balances, group, owed=False)
    creditors = _in_group_order(balances, group, owed=True)
    transfers = []
    debtor = creditor = 0
    while debtor < len(debtors) and creditor < len(creditors):
        paid = min(debtors[debtor][1], creditors[creditor][1])
        transfers.append(
            {
                "from": debtors[debtor][0],
                "to": creditors[creditor][0],
                "amount": format_paise(paid),
            }
        )
        debtors[debtor][1] -= paid
        creditors[creditor][1] -= paid
        debtor += debtors[debtor][1] == 0
        creditor += creditors[creditor][1] == 0
    return transfers
