from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from types import MappingProxyType

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.exceptions import BodyNotFound
from app.models import CelestialBody
from app.physics.kepler import get_escape_velocity, get_surface_gravity, get_sync_radius


@dataclass(frozen=True, slots=True)
class CelestialBodyData:
    id: int
    name: str
    mu_km3_s2: float
    radius_km: float
    rotation_period_s: float
    j2: float
    atmosphere_height_km: float
    soi_radius_km: float | None
    surface_gravity: float
    escape_velocity: float
    sync_orbit_radius: float

    @property
    def max_atmosphere_radius_km(self) -> float:
        return self.radius_km + self.atmosphere_height_km


class CelestialBodyCache:
    def __init__(self, bodies: Iterable[CelestialBodyData]) -> None:
        self.all: tuple[CelestialBodyData, ...] = tuple(bodies)
        self.by_id: Mapping[int, CelestialBodyData] = MappingProxyType(
            {b.id: b for b in self.all}
        )
        self.by_name: Mapping[str, CelestialBodyData] = MappingProxyType(
            {b.name.lower(): b for b in self.all}
        )

    def get_by_id(self, body_id: int) -> CelestialBodyData | None:
        return self.by_id.get(body_id)

    def get_by_name(self, name: str) -> CelestialBodyData | None:
        return self.by_name.get(name.lower())

    def require_by_name(self, name: str) -> CelestialBodyData:
        body = self.get_by_name(name)
        if body is None:
            raise BodyNotFound(
                detail={"msg": f"celestial body with name {name} not found"}
            )
        return body


_cache: CelestialBodyCache | None = None


def load_celestial_bodies(session: Session) -> CelestialBodyCache:
    stmt = select(
        CelestialBody.id,
        CelestialBody.name,
        CelestialBody.mu_km3_s2,
        CelestialBody.radius_km,
        CelestialBody.rotation_period_s,
        CelestialBody.j2,
        CelestialBody.atmosphere_height_km,
        CelestialBody.soi_radius_km,
    )
    result = session.execute(stmt)
    records = (
        CelestialBodyData(
            id=row.id,
            name=row.name,
            mu_km3_s2=row.mu_km3_s2,
            radius_km=row.radius_km,
            rotation_period_s=row.rotation_period_s,
            j2=row.j2,
            atmosphere_height_km=row.atmosphere_height_km,
            soi_radius_km=row.soi_radius_km,
            surface_gravity=get_surface_gravity(row.mu_km3_s2, row.radius_km),
            escape_velocity=get_escape_velocity(row.mu_km3_s2, row.radius_km),
            sync_orbit_radius=get_sync_radius(row.mu_km3_s2, row.radius_km),
        )
        for row in result.all()
    )
    return CelestialBodyCache(records)


def initialize_cache(session: Session) -> None:
    global _cache
    _cache = load_celestial_bodies(session)


def get_cache() -> CelestialBodyCache:
    if _cache is None:
        raise RuntimeError("Celestial body cache has not been initialized")
    return _cache
