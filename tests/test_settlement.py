"""The worked examples from SPEC.md, run straight against the engine."""

from collections import Counter

from app.ledger import split_expense
from app.settlement_engine import settle

GROUP = ["Dev", "Rhea", "Asha"]


def expense(payer, amount, participants):
    return {"payer": payer, "amount": amount, "participants": participants}


def totals(transfers):
    result = Counter()
    for transfer in transfers:
        result[(transfer["from"], transfer["to"])] += float(transfer["amount"])
    return dict(result)


def test_one_dinner_gives_the_earliest_name_the_leftover_rupee():
    transfers = settle([expense("Asha", "100.00", GROUP)], GROUP)
    assert transfers == [
        {"from": "Dev", "to": "Asha", "amount": "34.00"},
        {"from": "Rhea", "to": "Asha", "amount": "33.00"},
    ]


def test_second_dinner_gives_the_leftover_rupee_to_the_next_person():
    dinners = [expense("Asha", "100.00", GROUP)] * 2
    assert totals(settle(dinners, GROUP)) == {("Dev", "Asha"): 67.0, ("Rhea", "Asha"): 67.0}


def test_paise_stay_with_the_earliest_name_and_do_not_count_as_a_rupee():
    expenses = [
        expense("Asha", "100.00", GROUP),
        expense("Rhea", "10.50", ["Rhea", "Dev"]),
        expense("Asha", "100.00", GROUP),
    ]
    assert totals(settle(expenses, GROUP)) == {("Dev", "Asha"): 72.0, ("Rhea", "Asha"): 62.0}


def test_settlement_walks_debtors_and_creditors_in_group_order():
    group = ["Dev", "Rhea", "Asha", "Kabir"]
    expenses = [
        expense("Kabir", "200.00", ["Dev", "Rhea"]),
        expense("Asha", "100.00", ["Dev", "Rhea"]),
    ]
    assert settle(expenses, group) == [
        {"from": "Dev", "to": "Asha", "amount": "100.00"},
        {"from": "Dev", "to": "Kabir", "amount": "50.00"},
        {"from": "Rhea", "to": "Kabir", "amount": "150.00"},
    ]


def test_paying_only_for_yourself_creates_no_transfer():
    assert settle([expense("Asha", "50.00", ["Asha"])], GROUP) == []


def test_empty_participants_default_to_the_whole_group():
    transfers = settle([expense("Asha", "100.00", [])], GROUP)
    assert {t["from"]: t["amount"] for t in transfers} == {"Dev": "34.00", "Rhea": "33.00"}


def test_leftover_rupees_go_one_each_to_the_lowest_counts():
    counts = Counter()
    assert split_expense(10200, ["A", "B", "C", "D", "E"], counts) == [2100, 2100, 2000, 2000, 2000]
    assert split_expense(10200, ["A", "B", "C", "D", "E"], counts) == [2000, 2000, 2100, 2100, 2000]


def test_sub_rupee_amount_goes_to_the_first_name_only():
    counts = Counter()
    assert split_expense(50, ["A", "B"], counts) == [50, 0]
    assert counts == Counter()
