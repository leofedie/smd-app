"""Database storage tests using isolated test data."""

from datetime import date
from decimal import Decimal

import pytest

from ledger import storage
from ledger.db import Account

DAY = date(2026, 3, 31)


@pytest.fixture
def db(session):
    account = Account(name="checking")
    session.add(account)
    session.commit()
    return session


def test_add_and_load_a_transaction(db):
    storage.add_transaction(db, "checking", Decimal("-12.50"), "food", "Lunch", DAY)

    [loaded] = storage.load_transactions(db)

    assert loaded.date == DAY
    assert loaded.account == "checking"
    assert loaded.category == "food"
    assert loaded.description == "Lunch"
    assert loaded.amount == Decimal("-12.50")


def test_import_csv(session, tmp_path):
    path = tmp_path / "transactions.csv"
    path.write_text(
        "date,account,description,category,amount\n"
        "2026-01-01,checking,Salary,salary,2000.00\n"
        "2026-01-02,checking,Shopping,groceries,-65.15\n"
        "2026-01-15,savings,Transfer,transfer,300.00\n",
        encoding="utf-8",
    )

    count = storage.import_csv(session, path)
    loaded = storage.load_transactions(session)

    assert count == len(loaded) == 3
    assert [t.amount for t in loaded] == [
        Decimal("2000.00"),
        Decimal("-65.15"),
        Decimal("300.00"),
    ]


def test_an_unknown_account_is_refused(db):
    with pytest.raises(ValueError, match="there is no account"):
        storage.add_transaction(db, "credit", Decimal("-5.00"), "food", "Coffee", DAY)

    assert storage.load_transactions(db) == []


def test_a_fraction_of_a_cent_is_refused(db):
    with pytest.raises(ValueError, match="more than two decimals"):
        storage.add_transaction(
            db, "checking", Decimal("-1.005"), "food", "Coffee", DAY
        )

    assert storage.load_transactions(db) == []
