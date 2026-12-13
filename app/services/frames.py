import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.exceptions import BodyNotFound, PhysicsError
from app.models import CelestialBody
from app.physics.frames import eci_to_kepler, kepler_to_eci
from app.schemas.frames import ECIRequest, ECIResponse, KeplerRequest, KeplerResponse


def get_ECI_from_kepler(db: Session, data: KeplerRequest) -> ECIResponse:
    body = db.scalar(
        select(CelestialBody).where(CelestialBody.name.ilike(f"%{data.body}%"))
    )
    if body is None:
        raise BodyNotFound(
            detail={"msg": f"celestial body with name {data.body} not found"}
        )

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


def get_kepler_from_ECI(db: Session, data: ECIRequest) -> KeplerResponse:
    body = db.scalar(
        select(CelestialBody).where(CelestialBody.name.ilike(f"%{data.body}%"))
    )
    if body is None:
        raise BodyNotFound(
            detail={"msg": f"celestial body with name {data.body} not found"}
        )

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
