"""Automated HTTP tests for the ledger API."""

from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from ledger import api, storage
from ledger.db import Account

LUNCH = {
    "date": "2026-03-31",
    "account": "checking",
    "description": "Lunch with a client",
    "category": "restaurants",
    "amount": "-12.50",
}


@pytest.fixture
def client(session):
    for name in ("checking", "savings"):
        session.add(Account(name=name))
    session.commit()

    day = date(2026, 1, 10)
    storage.add_transaction(session, "checking", Decimal("-39.90"), "sport", "Gym", day)
    storage.add_transaction(session, "savings", Decimal("1.60"), "interest", "Pay", day)

    api.app.dependency_overrides[api.get_session] = lambda: session
    test_client = TestClient(api.app)

    try:
        yield test_client
    finally:
        test_client.close()
        api.app.dependency_overrides.clear()


def test_list_accounts(client):
    response = client.get("/api/accounts")
    expected = [
        {"name": "checking", "balance": "-39.90"},
        {"name": "savings", "balance": "1.60"},
    ]

    assert response.status_code == 200
    assert response.json() == expected


def test_get_a_transaction(client):
    response = client.get("/api/transactions/1")
    transaction = response.json()

    assert response.status_code == 200
    assert transaction["description"] == "Gym"
    assert transaction["amount"] == "-39.90"


def test_a_missing_transaction_is_404(client):
    response = client.get("/api/transactions/999")

    assert response.status_code == 404


def test_filter_by_category(client):
    response = client.get("/api/transactions", params={"category": "interest"})

    assert response.status_code == 200
    assert [row["id"] for row in response.json()] == [2]


def test_create_a_transaction(client):
    response = client.post("/api/transactions", json=LUNCH)
    expected = {**LUNCH, "id": 3}

    assert response.status_code == 201
    assert response.json() == expected


def test_an_unknown_account_is_400(client):
    invalid = {**LUNCH, "account": "credit"}
    response = client.post("/api/transactions", json=invalid)

    assert response.status_code == 400
    assert response.json()["detail"] == "there is no account called 'credit'"


def test_a_date_that_is_not_a_date_is_422(client):
    invalid = {**LUNCH, "date": "31/03/2026"}
    response = client.post("/api/transactions", json=invalid)

    assert response.status_code == 422


def test_delete_a_transaction(client):
    response = client.delete("/api/transactions/1")
    assert response.status_code == 204

    response = client.get("/api/transactions/1")
    assert response.status_code == 404

    response = client.delete("/api/transactions/1")
    assert response.status_code == 404


def test_cors_allowed_origin(client):
    response = client.get(
        "/api/accounts",
        headers={"Origin": "http://localhost:5500"},
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == ("http://localhost:5500")


def test_cors_disallowed_origin(client):
    response = client.get(
        "/api/accounts",
        headers={"Origin": "http://example.com"},
    )

    assert "access-control-allow-origin" not in response.headers


def test_cors_preflight(client):
    response = client.options(
        "/api/transactions",
        headers={
            "Origin": "http://localhost:5500",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == ("http://localhost:5500")
    assert "POST" in response.headers["access-control-allow-methods"]
