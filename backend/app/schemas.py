"""Request and response shapes. Amounts travel as exact decimal strings."""
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints

PositiveAmount = Annotated[Decimal, Field(gt=0, max_digits=14, decimal_places=2)]
Amount = Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)]
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class ConstantIn(BaseModel):
    value_amount: PositiveAmount


class ConstantOut(BaseModel):
    name: str
    value_amount: Decimal


class TemplateItemIn(BaseModel):
    name: Name
    parent_id: int | None = None
    value_amount: Amount | None = None
    note: str | None = None
    is_monthly: bool = True
    sort_order: int | None = None


class TemplateItemPatch(BaseModel):
    """Only the fields that are sent are changed; `parent_id: null` moves an item to the top level."""
    name: Name | None = None
    parent_id: int | None = None
    value_amount: Amount | None = None
    note: str | None = None
    is_monthly: bool | None = None
    sort_order: int | None = None


class TemplateItemOut(BaseModel):
    id: int
    parent_id: int | None
    name: str
    value_amount: Decimal | None
    note: str | None
    is_monthly: bool
    sort_order: int


class TemplateNode(TemplateItemOut):
    allocated_amount: Decimal
    children: list["TemplateNode"] = []


class TemplateOut(BaseModel):
    items: list[TemplateNode]
    needs_total: Decimal
    wants_total: Decimal
    monthly_pay: Decimal | None
    regular_savings: Decimal | None