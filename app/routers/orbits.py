from fastapi import APIRouter

from app.caches.body_cache import get_cache
from app.physics.kepler import (
    compute_escape,
    compute_orbit_properties,
    compute_vis_viva,
)
from app.physics.propagation import propagate_orbit
from app.schemas.orbits import (
    EscapeResponse,
    OrbitRequest,
    OrbitResponse,
    PropagateRequest,
    PropagateResponse,
    VisVivaRequest,
    VisVivaResponse,
)

router = APIRouter()


@router.post(
    "/orbit-properties",
    response_model=OrbitResponse,
    description="Compute period, apoapsis, periapsis, and other derived properties of an elliptical orbit.",
)
def orbit_properties(data: OrbitRequest):
    body = get_cache().require_by_name(data.body)
    return compute_orbit_properties(body.mu_km3_s2, body.radius_km, data.a_km, data.ecc)


@router.post(
    "/vis-viva",
    response_model=VisVivaResponse,
    description="Compute orbital speed at a given radius using the vis-viva equation.",
)
def orbital_speed(data: VisVivaRequest):
    body = get_cache().require_by_name(data.body)
    return compute_vis_viva(body.mu_km3_s2, data.a_km, data.radius)


@router.post(
    "/escape",
    response_model=EscapeResponse,
    description="Compute local escape speed at a given radius.",
)
def escape_speed(data: VisVivaRequest):
    body = get_cache().require_by_name(data.body)
    return compute_escape(body.mu_km3_s2, data.a_km, data.radius)


@router.post(
    "/propagate",
    response_model=PropagateResponse,
    description="Propagate Keplerian elements forward/backward by a time interval.",
)
def propagate_orbit_in_time(data: PropagateRequest):
    body = get_cache().require_by_name(data.body)
    return propagate_orbit(
        elements=data.elements_at_t0,
        mu=body.mu_km3_s2,
        R=body.radius_km,
        dt_s=data.dt_s,
        tol=1e-10,
    )
