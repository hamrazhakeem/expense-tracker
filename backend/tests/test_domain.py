"""Tests use real values from the sheet (see BUDGET_RULES.md section 7)."""
from decimal import Decimal
from fractions import Fraction

import pytest

from app.domain.formulas import (
    SavingsPosition, gap_to_target, identity_difference, monthly_total,
    regular_savings, repayment_per_month, roll_forward, savings_headroom,
)
from app.domain.money import to_display, to_money

TARGET = 203_790
OCTOBER = SavingsPosition(in_hand=32_164, net_savings=65_131)


def test_october_closing_relations():
    assert OCTOBER.still_owed == 32_967
    assert OCTOBER.gap_to_target(TARGET) == 171_626


def test_first_november_block_includes_one_time_amount():
    pos = roll_forward(OCTOBER, allocated=23_405, repayment=7_465,
                       withdrawn=39_056, one_time=60_720)
    assert pos.in_hand == 23_978
    assert pos.net_savings == 149_256
    assert pos.still_owed == 125_278
    assert pos.gap_to_target(TARGET) == 179_812


def test_december_block_does_not_add_one_time_again():
    nov = SavingsPosition(in_hand=23_978, net_savings=149_256)
    pos = roll_forward(nov, allocated=16_700, repayment=0, withdrawn=0)
    assert pos.in_hand == 40_678
    assert pos.net_savings == 165_956
    assert pos.still_owed == 125_278
    assert pos.gap_to_target(TARGET) == 163_112


def test_withdrawal_lowers_in_hand_raises_owed_keeps_net():
    start = SavingsPosition(in_hand=40_678, net_savings=165_956)
    after = roll_forward(start, allocated=0, repayment=0, withdrawn=1_700)
    assert after.in_hand == start.in_hand - 1_700
    assert after.still_owed == start.still_owed + 1_700
    assert after.net_savings == start.net_savings


def test_gap_never_below_zero():
    assert gap_to_target(TARGET, TARGET + 5_000) == 0


def test_template_totals_exclude_non_monthly_items():
    misc = [285, 332, 332, 139, 117, 200, 189, 567, 179, 168, 128, 154,
            125, 520, 250, 120, 349, 1_000]
    non_monthly = [251, 279, 285, 700, 68, 117, 80]
    items = [(a, True) for a in misc] + [(a, False) for a in non_monthly]
    assert monthly_total(items) == 5_154
    assert sum(non_monthly) == 1_780
    needs = 15_000 + 750 + 6_800 + 5_154 + 6_261
    assert needs == 33_965
    assert 6 * needs == TARGET


def test_regular_savings_from_template_values():
    assert regular_savings(56_672, 33_965, 5_976) == 16_731


def test_planned_repayment_is_exact_not_rounded():
    r = repayment_per_month(125_278, 18)
    assert r == Fraction(125_278, 18)
    assert to_display(r) == Decimal("6959.89")
    assert r * 18 == 125_278


def test_repayment_needs_positive_months():
    with pytest.raises(ValueError):
        repayment_per_month(100, 0)


def test_identity_first_november_block_original_allocation():
    # Allocated was 20,072 when the block was built; 3,333 was added later.
    assert identity_difference(29_188, 20_072, 7_465, 56_725) == 0
    # With extra income in the month's income it still balances.
    assert identity_difference(29_188, 23_405, 7_465, 56_725 + 3_333) == 0


def test_identity_december_block_shows_rounding_difference():
    assert identity_difference(39_972, 16_700, 0, 56_674) == 2


def test_headroom_december_block():
    needs, wants = 15_000 + 750 + 6_800 + 5_205 + 6_261, 5_956
    assert savings_headroom(56_672, needs, wants, 16_700, 0) == 0
    assert savings_headroom(56_672, needs, wants, 16_700, 500) == -500


def test_money_rejects_floats_and_accepts_exact_inputs():
    with pytest.raises(TypeError):
        to_money(0.1)
    assert to_money("6959.5") == Fraction(13_919, 2)
    assert to_money(Decimal("0.1")) == Fraction(1, 10)


def test_display_rounds_half_up_only_at_the_end():
    assert to_display(Fraction(5, 2), places=0) == Decimal("3")
    assert to_display(Fraction(-5, 2), places=0) == Decimal("-3")