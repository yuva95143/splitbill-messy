from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.currency_utils import parse_amount
from app.db import get_group, insert_expense, list_expenses
from app.exceptions import InvalidInput, NotFound, swallow
from app.models import expense_payload
from app.notifications import format_summary
from app.settlement_engine import settle
from app.validation import clean_name, clean_people

router = APIRouter()


def _clean_description(value):
    if value is None:
        return ""
    if not isinstance(value, str):
        raise InvalidInput("description")
    return value.strip()


def _check_expense(payload, members):
    payer = clean_name(payload.get("payer"), "payer")
    if payer not in members:
        raise InvalidInput("payer")
    amount = parse_amount(payload.get("amount"))
    chosen = payload.get("participants")
    if chosen is None:
        participants = list(members)
    else:
        participants = clean_people(chosen, "participants", members)
    return payer, f"{amount:.2f}", _clean_description(payload.get("description")), participants


@router.post("/groups/{group_id}/expenses")
@swallow
def post_expense(group_id: int, payload: dict):
    group = get_group(group_id)
    if group is None:
        raise NotFound("missing")
    payer, amount, description, participants = _check_expense(payload, group["participants"])
    expense_id = insert_expense(group_id, payer, amount, description, participants)
    return JSONResponse(
        status_code=201,
        content=expense_payload(expense_id, payer, amount, description, participants),
    )


@router.get("/groups/{group_id}/settlement")
@swallow
def read_settlement(group_id: int):
    group = get_group(group_id)
    if group is None:
        raise NotFound("missing")
    expenses = list_expenses(group_id)
    return JSONResponse(content={"transfers": settle(expenses, group["participants"])})


@router.get("/groups/{group_id}/summary")
@swallow
def read_summary(group_id: int):
    group = get_group(group_id)
    if group is None:
        raise NotFound("missing")
    transfers = settle(list_expenses(group_id), group["participants"])
    return JSONResponse(content={"summary": format_summary(group["name"], transfers)})
