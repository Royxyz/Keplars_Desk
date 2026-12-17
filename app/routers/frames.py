import numpy as np
from fastapi import APIRouter

from app.caches.body_cache import get_cache
from app.exceptions import PhysicsError
from app.physics.frames import eci_to_kepler, kepler_to_eci
from app.schemas.frames import ECIRequest, ECIResponse, KeplerRequest, KeplerResponse

router = APIRouter()


@router.post(
    "/elements-to-state",
    response_model=ECIResponse,
    description="Convert Keplerian elements to ECI position and velocity. Rejects orbits intersecting the body.",
)
def element_to_state(data: KeplerRequest):

    body = get_cache().require_by_name(data.body)

    if data.elements.a_km is not None:
        if data.elements.a_km <= body.radius_km:
            raise PhysicsError(
                detail={"msg": "semi-major axis must be greater than body radius"}
            )
        if (data.elements.a_km * (1 - data.elements.ecc)) <= body.radius_km:
            raise PhysicsError(
                detail={"msg": "periapsis must be greater than body radius"}
            )

    return kepler_to_eci(data.elements, body.mu_km3_s2, body.radius_km)


@router.post(
    "/state-to-elements",
    response_model=KeplerResponse,
    description="Convert ECI position and velocity to Keplerian elements. Rejects positions inside the body or zero velocity.",
)
def state_to_element(data: ECIRequest):
    body = get_cache().require_by_name(data.body)

    if np.linalg.norm(np.array(data.position_km)) <= body.radius_km:
        raise PhysicsError(
            detail={"msg": "current radius must be greater than body radius"}
        )
    if np.allclose(np.array(data.velocity_km_s), 0.0, rtol=0.0, atol=1e-9):
        raise PhysicsError(
            detail={"msg": "current velocity can not be the zero vector"}
        )

    return eci_to_kepler(
        data.position_km, data.velocity_km_s, body.mu_km3_s2, body.radius_km
    )
