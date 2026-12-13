from sqlalchemy.orm import Session

from app.physics.kepler import (
    compute_escape,
    compute_orbit_properties,
    compute_vis_viva,
)
from app.schemas.orbits import (
    EscapeResponse,
    OrbitRequest,
    OrbitResponse,
    VisVivaRequest,
    VisVivaResponse,
)
from app.services.bodies import get_body


def get_orbit_properties(db: Session, data: OrbitRequest) -> OrbitResponse:
    body = get_body(db, data.body_name)
    return compute_orbit_properties(body.mu_km3_s2, body.radius_km, data.a_km, data.ecc)


def get_vis_viva(db: Session, data: VisVivaRequest) -> VisVivaResponse:
    body = get_body(db, data.body_name)
    return compute_vis_viva(body.mu_km3_s2, data.a_km, data.radius)


def get_escape(db: Session, data: VisVivaRequest) -> EscapeResponse:
    body = get_body(db, data.body_name)
    return compute_escape(body.mu_km3_s2, data.a_km, data.radius)
