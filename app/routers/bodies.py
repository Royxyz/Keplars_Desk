from fastapi import APIRouter

from app.db import SessionDep
from app.schemas.bodies import BodyResponse
from app.services.bodies import get_bodies, get_body_by_name

router = APIRouter()


@router.get("/", response_model=list[BodyResponse])
def list_bodies(db: SessionDep):
    return get_bodies(db)


@router.get("/{name}", response_model=BodyResponse)
def bodies_by_name(db: SessionDep, body_name: str):
    return get_body_by_name(db, body_name)
