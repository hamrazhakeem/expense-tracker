"""Exact money arithmetic. Money is a Fraction; round only for display."""
from decimal import ROUND_HALF_UP, Decimal, localcontext
from fractions import Fraction

Money = Fraction


def to_money(value) -> Fraction:
    """Convert int, str, Decimal or Fraction to an exact Fraction.

    Floats are rejected: they cannot hold amounts like 0.1 exactly.
    """
    if isinstance(value, (bool, float)):
        raise TypeError("money must be int, str, Decimal or Fraction, not float")
    if isinstance(value, (int, str, Decimal, Fraction)):
        return Fraction(value)
    raise TypeError(f"cannot convert {type(value).__name__} to money")


def to_display(value, places: int = 2) -> Decimal:
    """Round an exact amount for display only (half up)."""
    value = to_money(value)
    with localcontext() as ctx:
        ctx.prec = 60
        exact = Decimal(value.numerator) / Decimal(value.denominator)
        return exact.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)