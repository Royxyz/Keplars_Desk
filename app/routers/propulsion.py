from fastapi import APIRouter

from app.caches.body_cache import get_cache
from app.physics.propulsion import compute_burn_time, rocket_equation
from app.schemas.propulsion import (
    BurnTimeRequest,
    BurnTimeResponse,
    RocketEqRequest,
    RocketEqResponse,
)

router = APIRouter()


@router.post("/plan/rocket-equation", response_model=RocketEqResponse)
def plan_rocket_equation(data: RocketEqRequest):
    return rocket_equation(data)


@router.post("/plan/burn-time", response_model=BurnTimeResponse)
def burn_time(data: BurnTimeRequest):
    if data.body_name:
        local_gravity_km_s2 = (
            get_cache().require_by_name(data.body_name).surface_gravity
        )
    else:
        local_gravity_km_s2 = 0.0
    return compute_burn_time(data, local_gravity_km_s2)
