import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("SPLITBILL_DB", str(tmp_path / "test.db"))
    monkeypatch.delenv("SPLITBILL_CURRENCY", raising=False)
    return TestClient(create_app())


def test_apostrophe_names_are_stored_as_given(client):
    body = {"name": "Pat's trip", "participants": ["O'Brien", "Asha"]}
    created = client.post("/groups", json=body)
    assert created.status_code == 201
    group = client.get(f"/groups/{created.json()['id']}").json()
    assert group["name"] == "Pat's trip"
    assert group["participants"] == ["O'Brien", "Asha"]


def test_apostrophe_payer_settles(client):
    body = {"name": "T", "participants": ["O'Brien", "Asha"]}
    group_id = client.post("/groups", json=body).json()["id"]
    body = {"payer": "O'Brien", "amount": "10.00", "description": "tea's"}
    assert client.post(f"/groups/{group_id}/expenses", json=body).status_code == 201
    transfers = client.get(f"/groups/{group_id}/settlement").json()["transfers"]
    assert transfers == [{"from": "Asha", "to": "O'Brien", "amount": "5.00"}]


def test_summary_uses_currency_label(client, monkeypatch):
    body = {"name": "T", "participants": ["Dev", "Asha"]}
    group_id = client.post("/groups", json=body).json()["id"]
    body = {"payer": "Asha", "amount": "10.00", "description": "x"}
    client.post(f"/groups/{group_id}/expenses", json=body)
    summary = client.get(f"/groups/{group_id}/summary").json()["summary"]
    assert summary == "T | Dev pays Asha Rs 5.00"
    monkeypatch.setenv("SPLITBILL_CURRENCY", "INR")
    assert "INR 5.00" in client.get(f"/groups/{group_id}/summary").json()["summary"]


def test_empty_group_summary_says_settled(client):
    group_id = client.post("/groups", json={"name": "T", "participants": ["Dev"]}).json()["id"]
    assert client.get(f"/groups/{group_id}/summary").json()["summary"] == "T is settled"
