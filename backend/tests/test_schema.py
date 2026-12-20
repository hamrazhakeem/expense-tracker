"""Schema checks against a real Postgres (start it with `docker compose up -d` in backend/)."""
from datetime import date
from decimal import Decimal

import pytest
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import create_engine, inspect, select
from sqlalchemy.exc import IntegrityError

from app.models import Base, Entry, Month, MonthItem, Withdrawal

TABLES = {"app_user", "constant", "template_item", "month", "month_item",
          "entry", "withdrawal", "savings_opening"}


def new_month(**kw):
    values = dict(month_start=date(2027, 1, 1), income_amount=Decimal("56672"),
                  allocated_amount=Decimal("16700"))
    return Month(**{**values, **kw})


def test_migration_matches_models(migrated_url):
    url, _ = migrated_url
    with create_engine(url).connect() as conn:
        assert TABLES <= set(inspect(conn).get_table_names())
        diff = compare_metadata(MigrationContext.configure(conn), Base.metadata)
    assert diff == []


def test_money_is_exact(session):
    month = new_month(repayment_amount=Decimal("6959.89"))
    session.add(month)
    session.flush()
    session.expire_all()
    assert month.repayment_amount == Decimal("6959.89")


def test_month_start_must_be_the_first(session):
    session.add(new_month(month_start=date(2027, 1, 15)))
    with pytest.raises(IntegrityError):
        session.flush()


def test_withdrawal_must_be_positive(session):
    month = new_month()
    month.withdrawals.append(Withdrawal(withdrawn_amount=Decimal("0")))
    session.add(month)
    with pytest.raises(IntegrityError):
        session.flush()


def test_deleting_a_month_removes_its_rows(session):
    month = new_month()
    item = MonthItem(name="Food", value_amount=Decimal("6261"))
    month.items.append(item)
    month.withdrawals.append(Withdrawal(withdrawn_amount=Decimal("500")))
    month.withdrawals.append(Withdrawal(withdrawn_amount=Decimal("1200")))
    session.add(month)
    session.flush()
    session.add(Entry(month_item_id=item.id, spent_amount=Decimal("250")))
    session.flush()
    assert sum(w.withdrawn_amount for w in month.withdrawals) == Decimal("1700")

    session.delete(month)
    session.flush()
    for model in (MonthItem, Entry, Withdrawal):
        assert session.scalars(select(model)).first() is None