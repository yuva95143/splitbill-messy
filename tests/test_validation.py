import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("SPLITBILL_DB", str(tmp_path / "test.db"))
    return TestClient(create_app())


@pytest.fixture
def group_id(client):
    created = client.post("/groups", json={"name": "Trip", "participants": ["Asha", "Dev", "Rhea"]})
    return created.json()["id"]


def add_expense(client, group_id, **fields):
    body = {"payer": "Asha", "amount": "90.00", "description": "cab"}
    body.update(fields)
    return client.post(f"/groups/{group_id}/expenses", json=body)


def test_missing_group_is_404(client):
    assert client.get("/groups/999").status_code == 404
    assert client.get("/groups/999/settlement").status_code == 404
    assert add_expense(client, 999).status_code == 404


BAD_AMOUNTS = ["abc", "", "-5.00", "0.00", "nan", "inf", "1.234", None, True, ["1"]]


@pytest.mark.parametrize("amount", BAD_AMOUNTS)
def test_bad_amount_is_refused(client, group_id, amount):
    assert add_expense(client, group_id, amount=amount).status_code in (400, 422)


def test_unknown_payer_or_participant_is_refused(client, group_id):
    assert add_expense(client, group_id, payer="Zed").status_code in (400, 422)
    assert add_expense(client, group_id, participants=["Asha", "Zed"]).status_code in (400, 422)


@pytest.mark.parametrize("body", [
    {"name": "  ", "participants": ["Asha"]},
    {"name": "Trip", "participants": ["Asha", " "]},
    {"name": "Trip", "participants": []},
])
def test_blank_names_are_refused(client, body):
    assert client.post("/groups", json=body).status_code in (400, 422)


def test_omitted_participants_default_to_whole_group(client, group_id):
    response = add_expense(client, group_id)
    assert response.json()["participants"] == ["Asha", "Dev", "Rhea"]
    transfers = client.get(f"/groups/{group_id}/settlement").json()["transfers"]
    assert {t["from"]: t["amount"] for t in transfers} == {"Dev": "30.00", "Rhea": "30.00"}


def test_expense_without_description_is_stored_with_blank_description(client, group_id):
    response = client.post(f"/groups/{group_id}/expenses", json={"payer": "Asha", "amount": "9.00"})
    assert response.status_code == 201
    assert response.json()["description"] == ""


def test_summary_of_missing_group_is_404(client):
    assert client.get("/groups/999/summary").status_code == 404
