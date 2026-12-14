from fastapi import APIRouter

from app.db import SessionDep
from app.schemas.orbits import (
    EscapeResponse,
    OrbitRequest,
    OrbitResponse,
    PropagateRequest,
    PropagateResponse,
    VisVivaRequest,
    VisVivaResponse,
)
from app.services.orbits import (
    get_escape,
    get_orbit_properties,
    get_vis_viva,
    propagate_orbit_service,
)

router = APIRouter()


@router.post("/orbit-properties", response_model=OrbitResponse)
def orbit_properties(db: SessionDep, data: OrbitRequest):
    return get_orbit_properties(db, data)


@router.post("/vis-viva", response_model=VisVivaResponse)
def orbital_speed(db: SessionDep, data: VisVivaRequest):
    return get_vis_viva(db, data)


@router.post("/escape", response_model=EscapeResponse)
def escape_speed(db: SessionDep, data: VisVivaRequest):
    return get_escape(db, data)


@router.post("/propagate", response_model=PropagateResponse)
def propagate_orbit(db: SessionDep, data: PropagateRequest):
    return propagate_orbit_service(db, data)
