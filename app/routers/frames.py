from fastapi import APIRouter

from app.db import SessionDep
from app.schemas.frames import ECIRequest, ECIResponse, KeplerRequest, KeplerResponse
from app.services.frames import get_ECI_from_kepler, get_kepler_from_ECI

router = APIRouter()


@router.post("/elements-to-state", response_model=ECIResponse)
def element_to_state(db: SessionDep, data: KeplerRequest):
    return get_ECI_from_kepler(db, data)


@router.post("/state-to-elements", response_model=KeplerResponse)
def state_to_element(db: SessionDep, data: ECIRequest):
    return get_kepler_from_ECI(db, data)
