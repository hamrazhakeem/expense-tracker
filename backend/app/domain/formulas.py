"""The budget formulas, exactly as written in BUDGET_RULES.md.

Every function takes and returns exact amounts (Fraction).
"""
from dataclasses import dataclass
from fractions import Fraction

from .money import to_money

ZERO = Fraction(0)


def monthly_total(items) -> Fraction:
    """Sum (amount, in_monthly_total) pairs, skipping non-monthly items."""
    return sum((to_money(a) for a, in_total in items if in_total), ZERO)


def regular_savings(monthly_pay, needs, wants) -> Fraction:
    """Regular Savings = Monthly Pay - Needs - Wants."""
    return to_money(monthly_pay) - to_money(needs) - to_money(wants)


def in_hand(last_in_hand, allocated, repayment, withdrawn) -> Fraction:
    """In Hand = last In Hand + Allocated + Repayment - Withdrawn."""
    return (to_money(last_in_hand) + to_money(allocated)
            + to_money(repayment) - to_money(withdrawn))


def net_savings(last_net_savings, allocated, one_time=0) -> Fraction:
    """Net Savings = last Net Savings + Allocated.

    `one_time` is for the single 60,720 in the sheet's first November block.
    The app seeds opening values instead, so it never passes it.
    """
    return to_money(last_net_savings) + to_money(allocated) + to_money(one_time)


def still_owed(net, held) -> Fraction:
    """Still Owed = Net Savings - In Hand."""
    return to_money(net) - to_money(held)


def gap_to_target(target, held) -> Fraction:
    """Gap to Target = Emergency Fund Target - In Hand, never below 0."""
    return max(ZERO, to_money(target) - to_money(held))


def repayment_per_month(owed, months_left) -> Fraction:
    """Repayment = Still Owed / months left (exact, never rounded)."""
    if months_left <= 0:
        raise ValueError("months_left must be positive")
    return to_money(owed) / months_left


def identity_difference(total, allocated, repayment, income) -> Fraction:
    """Income - (Total + Allocated + Repayment). 0 means the month balances."""
    return to_money(income) - (to_money(total) + to_money(allocated)
                               + to_money(repayment))


def savings_headroom(monthly_pay, needs, wants, allocated, repayment) -> Fraction:
    """Pay - Needs - Wants - Allocated - Repayment. Negative means trim."""
    return (regular_savings(monthly_pay, needs, wants)
            - to_money(allocated) - to_money(repayment))


@dataclass(frozen=True)
class SavingsPosition:
    """The two running balances carried from month to month."""
    in_hand: Fraction
    net_savings: Fraction

    @property
    def still_owed(self) -> Fraction:
        return still_owed(self.net_savings, self.in_hand)

    def gap_to_target(self, target) -> Fraction:
        return gap_to_target(target, self.in_hand)


def roll_forward(prev: SavingsPosition, allocated, repayment, withdrawn,
                 one_time=0) -> SavingsPosition:
    """Apply one month to the previous position."""
    return SavingsPosition(
        in_hand=in_hand(prev.in_hand, allocated, repayment, withdrawn),
        net_savings=net_savings(prev.net_savings, allocated, one_time),
    )