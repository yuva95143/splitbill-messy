from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.db import get_group, insert_group
from app.exceptions import NotFound, swallow
from app.models import group_payload
from app.validation import clean_name, clean_people

router = APIRouter()


def _require_group(payload):
    name = clean_name(payload.get("name"), "name")
    return name, clean_people(payload.get("participants"), "participants")


@router.post("/groups")
@swallow
def post_group(payload: dict):
    name, participants = _require_group(payload)
    group_id = insert_group(name, participants)
    return JSONResponse(status_code=201, content=group_payload(group_id, name, participants))


@router.get("/groups/{group_id}")
@swallow
def read_group(group_id: int):
    group = get_group(group_id)
    if group is None:
        raise NotFound("missing")
    return JSONResponse(content=group)
