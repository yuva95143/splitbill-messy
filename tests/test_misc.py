import pytest
from fastapi.testclient import TestClient

from app import demo
from app.exceptions import swallow
from app.main import create_app
from app.validation import clean_people


def test_unexpected_error_is_a_500():
    @swallow
    def boom():
        raise RuntimeError("x")

    assert boom().status_code == 500


def test_demo_prints_the_dinner_settlement(capsys):
    demo.main()
    out = capsys.readouterr().out
    assert "Rhea pays Asha ₹33.00" in out
    assert "Dev pays Asha ₹34.00" in out


@pytest.mark.parametrize("people", [None, [], "Asha", [1], ["Asha", "Asha"], ["Asha", " "]])
def test_clean_people_rejects_bad_lists(people):
    with pytest.raises(ValueError):
        clean_people(people, "participants")


def test_duplicate_participants_are_refused(tmp_path, monkeypatch):
    monkeypatch.setenv("SPLITBILL_DB", str(tmp_path / "t.db"))
    client = TestClient(create_app())
    response = client.post("/groups", json={"name": "T", "participants": ["Asha", "Asha"]})
    assert response.status_code == 400
    assert client.post("/groups", json=["not", "a", "dict"]).status_code == 422


def test_bad_description_is_refused(tmp_path, monkeypatch):
    monkeypatch.setenv("SPLITBILL_DB", str(tmp_path / "t.db"))
    client = TestClient(create_app())
    group_id = client.post("/groups", json={"name": "T", "participants": ["Asha"]}).json()["id"]
    body = {"payer": "Asha", "amount": "5.00", "description": 5}
    assert client.post(f"/groups/{group_id}/expenses", json=body).status_code == 400
    body = {"payer": "Asha", "amount": "5.00", "participants": ["Asha", "Asha"]}
    assert client.post(f"/groups/{group_id}/expenses", json=body).status_code == 400


@pytest.mark.parametrize("error", [KeyError("x"), ValueError("x"), LookupError("x")])
def test_foreign_errors_are_500_not_client_errors(error):
    @swallow
    def boom():
        raise error

    assert boom().status_code == 500


def test_huge_amount_is_refused(tmp_path, monkeypatch):
    monkeypatch.setenv("SPLITBILL_DB", str(tmp_path / "t.db"))
    client = TestClient(create_app())
    group_id = client.post("/groups", json={"name": "T", "participants": ["Asha"]}).json()["id"]
    for amount in ("1e300", "1000000001.00", 1e300):
        body = {"payer": "Asha", "amount": amount, "description": "x"}
        assert client.post(f"/groups/{group_id}/expenses", json=body).status_code == 400
    body = {"payer": "Asha", "amount": "1000000000.00", "description": "x"}
    assert client.post(f"/groups/{group_id}/expenses", json=body).status_code == 201


def test_legacy_env_vars_still_work(monkeypatch):
    from app import config

    for name in ("SPLITBILL_DB", "SPLITBILL_CURRENCY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("DB_PATH", "legacy.db")
    monkeypatch.setenv("CURRENCY", "USD")
    assert config.database_path() == "legacy.db"
    assert config.currency_label() == "USD"
    monkeypatch.setenv("SPLITBILL_DB", "new.db")
    monkeypatch.setenv("SPLITBILL_CURRENCY", "INR")
    assert config.database_path() == "new.db"
    assert config.currency_label() == "INR"
