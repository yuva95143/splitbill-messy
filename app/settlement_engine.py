from decimal import Decimal

PAISE_PER_RUPEE = 100


def to_paise(amount):
    return int(Decimal(str(amount).strip()) * PAISE_PER_RUPEE)


def format_paise(paise):
    return f"{paise // PAISE_PER_RUPEE}.{paise % PAISE_PER_RUPEE:02d}"


def split_shares(total, count):
    """Split total paise across count people in whole rupees; leftover rupees go to the earliest."""
    unit = PAISE_PER_RUPEE if total % PAISE_PER_RUPEE == 0 else 1
    base, extra = divmod(total // unit, count)
    return [(base + (1 if index < extra else 0)) * unit for index in range(count)]


def balances_for(expenses, members):
    balances = {member: 0 for member in members}
    for expense in expenses:
        total = to_paise(expense["amount"])
        participants = expense["participants"] or list(members)
        balances[expense["payer"]] += total
        for person, share in zip(participants, split_shares(total, len(participants)), strict=True):
            balances[person] -= share
    return balances


def _sorted_side(balances, sign):
    return sorted((sign * amount, name) for name, amount in balances.items() if sign * amount > 0)


def settle(expenses, members):
    balances = balances_for(expenses, members)
    debtors = _sorted_side(balances, -1)
    creditors = _sorted_side(balances, 1)
    transfers = []
    i = j = 0
    while i < len(debtors) and j < len(creditors):
        owed, debtor = debtors[i]
        due, creditor = creditors[j]
        paid = min(owed, due)
        transfers.append({"from": debtor, "to": creditor, "amount": format_paise(paid)})
        debtors[i] = (owed - paid, debtor)
        creditors[j] = (due - paid, creditor)
        i += debtors[i][0] == 0
        j += creditors[j][0] == 0
    return transfers
