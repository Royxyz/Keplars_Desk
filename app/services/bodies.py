from sqlalchemy import select
from sqlalchemy.orm import Session

from app.exceptions import BodyNotFound
from app.models import CelestialBody
from app.physics.kepler import get_escape_velocity, get_surface_gravity, get_sync_radius
from app.schemas.bodies import BodyResponse


def get_bodies(db: Session):
    bodies = list(db.scalars(select(CelestialBody)).all())
    results = []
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


def get_body_by_name(db: Session, name: str):
    body = get_body(db, name)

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


def get_body(db: Session, body_name: str):
    body = db.scalar(
        select(CelestialBody).where(CelestialBody.name.ilike(f"%{body_name}%"))
    )

    if body is None:
        raise BodyNotFound(
            detail={"msg": f"celestial body with name {body_name} not found"}
        )

    return body
