from fastapi import APIRouter

from app.db import SessionDep
from app.schemas.orbits import OrbitRequest, OrbitResponse
from app.services.orbits import get_orbit_properties

router = APIRouter()


@router.post("/orbit_properties", response_model=OrbitResponse)
def orbit_properties(db: SessionDep, data: OrbitRequest):
    return get_orbit_properties(db, data, 0)


@router.post("/vis_viva")
def orbital_speed(db: SessionDep, data: OrbitRequest):
    return get_orbit_properties(db, data, 1)


@router.post("/escape")
def escape_speed(db: SessionDep, data: OrbitRequest):
    return get_orbit_properties(db, data, 2)
