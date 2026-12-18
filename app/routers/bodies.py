from fastapi import APIRouter

from app.caches.body_cache import get_cache
from app.physics.kepler import get_escape_velocity, get_surface_gravity, get_sync_radius
from app.schemas.bodies import BodyResponse

router = APIRouter()


@router.get(
    "/",
    response_model=list[BodyResponse],
    description="List all celestial bodies with physical parameters and derived values (surface gravity, escape velocity, synchronous radius).",
)
def list_bodies():
    bodies = get_cache().all
    results: list[BodyResponse] = []
    for body in bodies:
        resultBody = BodyResponse(
            id=body.id,
            name=body.name,
            mu_km3_s2=body.mu_km3_s2,
            radius_km=body.radius_km,
            rotation_period_s=body.rotation_period_s,
            j2=body.j2,
            atmosphere_height_km=body.atmosphere_height_km,
            soi_radius_km=body.soi_radius_km,
            surface_gravity=get_surface_gravity(body.mu_km3_s2, body.radius_km),
            escape_velocity=get_escape_velocity(body.mu_km3_s2, body.radius_km),
            sync_orbit_radius=get_sync_radius(body.mu_km3_s2, body.rotation_period_s),
        )
        results.append(resultBody)

    return results


@router.get(
    "/{name}",
    response_model=BodyResponse,
    description="Get one celestial body by name (case-insensitive) including derived surface gravity, escape velocity, and synchronous radius.",
)
def bodies_by_name(name: str):
    body = get_cache().require_by_name(name)
    resultBody = BodyResponse(
        id=body.id,
        name=body.name,
        mu_km3_s2=body.mu_km3_s2,
        radius_km=body.radius_km,
        rotation_period_s=body.rotation_period_s,
        j2=body.j2,
        atmosphere_height_km=body.atmosphere_height_km,
        soi_radius_km=body.soi_radius_km,
        surface_gravity=get_surface_gravity(body.mu_km3_s2, body.radius_km),
        escape_velocity=get_escape_velocity(body.mu_km3_s2, body.radius_km),
        sync_orbit_radius=get_sync_radius(body.mu_km3_s2, body.rotation_period_s),
    )

    return resultBody
