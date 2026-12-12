from app.settlement_engine import settle, split_shares


def expense(payer, amount, participants):
    return {"payer": payer, "amount": amount, "participants": participants}


def test_leftover_rupee_goes_to_earlier_names():
    assert split_shares(10000, 3) == [3400, 3300, 3300]
    assert split_shares(10200, 5) == [2100, 2100, 2000, 2000, 2000]


def test_dinner_example_from_spec():
    members = ["Dev", "Rhea", "Asha"]
    transfers = settle([expense("Asha", "100.00", members)], members)
    assert transfers == [
        {"from": "Rhea", "to": "Asha", "amount": "33.00"},
        {"from": "Dev", "to": "Asha", "amount": "34.00"},
    ]


def test_paying_only_for_yourself_creates_no_transfer():
    assert settle([expense("Asha", "50.00", ["Asha"])], ["Asha", "Dev"]) == []


def test_omitted_participants_split_across_group_in_order():
    members = ["Dev", "Rhea", "Asha"]
    transfers = settle([expense("Asha", "100.00", [])], members)
    assert {t["from"]: t["amount"] for t in transfers} == {"Dev": "34.00", "Rhea": "33.00"}


def test_fractional_total_is_split_in_paise():
    assert split_shares(10050, 3) == [3350, 3350, 3350]
    assert split_shares(10001, 3) == [3334, 3334, 3333]
    assert sum(split_shares(10001, 3)) == 10001


def test_fractional_total_settles_exactly():
    members = ["Dev", "Rhea", "Asha"]
    transfers = settle([expense("Asha", "100.01", members)], members)
    assert {t["from"]: t["amount"] for t in transfers} == {"Dev": "33.34", "Rhea": "33.34"}
