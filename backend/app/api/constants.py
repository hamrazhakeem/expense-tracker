from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_session
from app.models import Constant
from app.schemas import ConstantIn, ConstantOut

# The fixed v1 set (D-004, D-010). Custom constants are V2-07.
NAMES = ("emergency_fund_target", "monthly_pay", "planned_repayment")

router = APIRouter(prefix="/constants", tags=["constants"])


@router.get("")
def list_constants(session: Session = Depends(get_session)) -> dict[str, Decimal | None]:
    values: dict[str, Decimal | None] = {name: None for name in NAMES}
    for row in session.scalars(select(Constant)):
        values[row.name] = row.value_amount
    return values


@router.put("/{name}")
def set_constant(name: str, body: ConstantIn,
                 session: Session = Depends(get_session)) -> ConstantOut:
    if name not in NAMES:
        raise HTTPException(404, f"unknown constant: {name}")
    row = session.scalar(select(Constant).where(Constant.name == name))
    if row is None:
        row = Constant(name=name, value_amount=body.value_amount)
        session.add(row)
    else:
        row.value_amount = body.value_amount
    session.commit()
    return ConstantOut(name=name, value_amount=row.value_amount)