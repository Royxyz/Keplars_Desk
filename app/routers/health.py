from fastapi import APIRouter
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.db import SessionDep
from app.exceptions import ServiceUnavailable

router = APIRouter()


@router.get("/")
def root():
    return {"status": "ok", "name": settings.app_name}


@router.get("/health")
def db_check(db: SessionDep):
    try:
        db.execute(text("SELECT 1"))
        return {
            "status": "ok",
            "app": settings.app_name,
            "database": str(settings.database_url),
        }
    except SQLAlchemyError:
        raise ServiceUnavailable()
