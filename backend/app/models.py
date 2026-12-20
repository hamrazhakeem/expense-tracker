"""Database schema (D-012 naming standard).

Computed values (balances, In Hand, Net Savings, Still Owed, Gap to Target)
are never stored: `domain/` computes them on read.
"""
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (BigInteger, Boolean, CheckConstraint, Date, DateTime,
                        ForeignKey, Identity, Integer, MetaData, Numeric, Text,
                        func, text)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

# Named constraints keep Alembic migrations deterministic.
NAMING = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

Money = Numeric(14, 2)


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING)

    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class AppUser(Base):
    """The single v1 user, created by a command-line script (D-011)."""
    __tablename__ = "app_user"

    name: Mapped[str] = mapped_column(Text)
    email: Mapped[str] = mapped_column(Text, unique=True)
    password_hash: Mapped[str] = mapped_column(Text)


class Constant(Base):
    """Typed constants (D-010): emergency_fund_target, monthly_pay, planned_repayment."""
    __tablename__ = "constant"

    name: Mapped[str] = mapped_column(Text, unique=True)
    value_amount: Mapped[Decimal] = mapped_column(Money)


class TemplateItem(Base):
    """Price Template tree. Only leaves hold an amount; a parent's Allocated is the sum of its children."""
    __tablename__ = "template_item"

    template_item_id: Mapped[int | None] = mapped_column(
        ForeignKey("template_item.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(Text)
    value_amount: Mapped[Decimal | None] = mapped_column(Money)
    note: Mapped[str | None] = mapped_column(Text)
    is_monthly: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    formula: Mapped[str | None] = mapped_column(Text)  # unused in v1 (V2-01)
    sort_order: Mapped[int] = mapped_column(Integer, server_default=text("0"))


class Month(Base):
    __tablename__ = "month"
    __table_args__ = (
        CheckConstraint("extract(day from month_start) = 1", name="month_start_is_first"),
    )

    month_start: Mapped[date] = mapped_column(Date, unique=True)
    income_amount: Mapped[Decimal] = mapped_column(Money)
    allocated_amount: Mapped[Decimal] = mapped_column(Money)
    repayment_amount: Mapped[Decimal] = mapped_column(Money, server_default=text("0"))

    items: Mapped[list["MonthItem"]] = relationship(cascade="all, delete-orphan")
    withdrawals: Mapped[list["Withdrawal"]] = relationship(cascade="all, delete-orphan")


class MonthItem(Base):
    """A month's snapshot of the template. Edits here never change the template or other months."""
    __tablename__ = "month_item"

    month_id: Mapped[int] = mapped_column(
        ForeignKey("month.id", ondelete="CASCADE"), index=True)
    month_item_id: Mapped[int | None] = mapped_column(
        ForeignKey("month_item.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(Text)
    value_amount: Mapped[Decimal | None] = mapped_column(Money)
    note: Mapped[str | None] = mapped_column(Text)
    is_monthly: Mapped[bool] = mapped_column(Boolean, server_default=text("true"))
    formula: Mapped[str | None] = mapped_column(Text)
    sort_order: Mapped[int] = mapped_column(Integer, server_default=text("0"))


class Entry(Base):
    """A spend recorded against a top-level parent. Balance = Allocated - sum(spent_amount).

    Negative amounts are corrections.
    """
    __tablename__ = "entry"

    month_item_id: Mapped[int] = mapped_column(
        ForeignKey("month_item.id", ondelete="CASCADE"), index=True)
    spent_amount: Mapped[Decimal] = mapped_column(Money)
    note: Mapped[str | None] = mapped_column(Text)


class Withdrawal(Base):
    """One amount taken out of savings (D-014). Withdrawn = sum of the month's rows."""
    __tablename__ = "withdrawal"
    __table_args__ = (
        CheckConstraint("withdrawn_amount > 0", name="withdrawn_amount_positive"),
    )

    month_id: Mapped[int] = mapped_column(
        ForeignKey("month.id", ondelete="CASCADE"), index=True)
    withdrawn_amount: Mapped[Decimal] = mapped_column(Money)
    note: Mapped[str | None] = mapped_column(Text)


class SavingsOpening(Base):
    """Running balances carried in from the sheet (D-013). One row, applying from `month_start`."""
    __tablename__ = "savings_opening"
    __table_args__ = (
        CheckConstraint("extract(day from month_start) = 1", name="month_start_is_first"),
    )

    month_start: Mapped[date] = mapped_column(Date, unique=True)
    in_hand_amount: Mapped[Decimal] = mapped_column(Money)
    net_savings_amount: Mapped[Decimal] = mapped_column(Money)