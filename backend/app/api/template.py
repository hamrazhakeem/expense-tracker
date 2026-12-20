from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.db import get_session
from app.domain.formulas import monthly_total, regular_savings
from app.domain.money import to_display
from app.models import Constant, TemplateItem
from app.schemas import (TemplateItemIn, TemplateItemOut, TemplateItemPatch,
                         TemplateNode, TemplateOut)

router = APIRouter(prefix="/template", tags=["template"])

WANTS = "Wants"  # D-015: Wants is the top-level parent with this name; Needs is every other one.


def _all_items(session: Session) -> list[TemplateItem]:
    return list(session.scalars(
        select(TemplateItem).order_by(TemplateItem.sort_order, TemplateItem.id)))


def _out(item: TemplateItem) -> TemplateItemOut:
    return TemplateItemOut(
        id=item.id, parent_id=item.template_item_id, name=item.name,
        value_amount=item.value_amount, note=item.note,
        is_monthly=item.is_monthly, sort_order=item.sort_order)


def _tree(items: list[TemplateItem]) -> list[TemplateNode]:
    """Nest the flat rows. A parent's Allocated is the sum of its monthly children."""
    children_of = defaultdict(list)
    for item in items:
        children_of[item.template_item_id].append(item)

    def node(item: TemplateItem) -> TemplateNode:
        kids = [node(child) for child in children_of[item.id]]
        if kids:
            allocated = monthly_total((k.allocated_amount, k.is_monthly) for k in kids)
        else:
            allocated = item.value_amount or 0
        return TemplateNode(**_out(item).model_dump(),
                            allocated_amount=to_display(allocated), children=kids)

    return [node(item) for item in children_of[None]]


def _get(session: Session, item_id: int, what: str = "item") -> TemplateItem:
    item = session.get(TemplateItem, item_id)
    if item is None:
        raise HTTPException(404, f"{what} not found")
    return item


def _descendant_ids(items: list[TemplateItem], item_id: int) -> set[int]:
    children_of = defaultdict(list)
    for item in items:
        children_of[item.template_item_id].append(item.id)
    found, stack = set(), [item_id]
    while stack:
        for child in children_of[stack.pop()]:
            found.add(child)
            stack.append(child)
    return found


@router.get("")
def get_template(session: Session = Depends(get_session)) -> TemplateOut:
    top = _tree(_all_items(session))
    needs = monthly_total((n.allocated_amount, n.is_monthly) for n in top if n.name != WANTS)
    wants = monthly_total((n.allocated_amount, n.is_monthly) for n in top if n.name == WANTS)
    pay = session.scalar(select(Constant.value_amount).where(Constant.name == "monthly_pay"))
    return TemplateOut(
        items=top, needs_total=to_display(needs), wants_total=to_display(wants),
        monthly_pay=pay,
        regular_savings=None if pay is None else to_display(regular_savings(pay, needs, wants)))


@router.post("/items", status_code=201)
def create_item(body: TemplateItemIn, session: Session = Depends(get_session)) -> TemplateItemOut:
    if body.parent_id is not None:
        parent = _get(session, body.parent_id, "parent")
        parent.value_amount = None  # only leaves hold an amount
    sort_order = body.sort_order
    if sort_order is None:
        siblings = (TemplateItem.template_item_id.is_(None) if body.parent_id is None
                    else TemplateItem.template_item_id == body.parent_id)
        last = session.scalar(select(func.max(TemplateItem.sort_order)).where(siblings))
        sort_order = 0 if last is None else last + 1
    item = TemplateItem(
        template_item_id=body.parent_id, name=body.name, value_amount=body.value_amount,
        note=body.note, is_monthly=body.is_monthly, sort_order=sort_order)
    session.add(item)
    session.commit()
    return _out(item)


@router.patch("/items/{item_id}")
def update_item(item_id: int, body: TemplateItemPatch,
                session: Session = Depends(get_session)) -> TemplateItemOut:
    item = _get(session, item_id)
    sent = body.model_fields_set
    items = _all_items(session)
    has_children = any(i.template_item_id == item.id for i in items)

    for field in ("name", "is_monthly", "sort_order"):
        if field in sent and getattr(body, field) is None:
            raise HTTPException(422, f"{field} cannot be null")
    if "value_amount" in sent and body.value_amount is not None and has_children:
        raise HTTPException(422, "only items without children hold an amount")
    if "parent_id" in sent and body.parent_id is not None:
        if body.parent_id == item.id or body.parent_id in _descendant_ids(items, item.id):
            raise HTTPException(422, "an item cannot be moved under itself")
        _get(session, body.parent_id, "parent").value_amount = None

    if "parent_id" in sent:
        item.template_item_id = body.parent_id
    for field in ("name", "value_amount", "note", "is_monthly", "sort_order"):
        if field in sent:
            setattr(item, field, getattr(body, field))
    session.commit()
    return _out(item)


@router.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int, session: Session = Depends(get_session)) -> Response:
    _get(session, item_id)
    session.execute(delete(TemplateItem).where(TemplateItem.id == item_id))  # children cascade in the database
    session.commit()
    return Response(status_code=204)