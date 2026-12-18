from pydantic import BaseModel, ConfigDict, Field


class BodyResponse(BaseModel):
    """Celestial body constants and derived physical properties."""

    model_config = ConfigDict(from_attributes=True, extra="ignore")

    id: int
    name: str
    mu_km3_s2: float = Field(description="Gravitational parameter [km³/s²]")
    radius_km: float = Field(description="Equatorial radius [km]")
    rotation_period_s: float = Field(description="Sidereal rotation period [s]")
    j2: float = Field(description="J2 zonal harmonic coefficient")
    atmosphere_height_km: float = Field(description="Atmosphere height [km]")
    soi_radius_km: float | None = Field(
        default=None, description="Sphere of influence radius [km]"
    )
    surface_gravity: float = Field(description="Surface gravity [m/s²]")
    escape_velocity: float = Field(description="Surface escape velocity [km/s]")
    sync_orbit_radius: float = Field(
        description="Synchronous (geostationary) orbit radius [km]"
    )
