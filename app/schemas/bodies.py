from pydantic import BaseModel, ConfigDict


class BodyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, extra="ignore")

    id: int
    name: str
    mu_km3_s2: float
    radius_km: float
    rotation_period_s: float
    j2: float
    atmosphere_height_km: float
    soi_radius_km: float | None = None
    surface_gravity: float
    escape_velocity: float
    sync_orbit_radius: float
