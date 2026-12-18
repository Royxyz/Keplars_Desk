from typing import Literal, TypeAlias

from pydantic import BaseModel, Field, FiniteFloat, model_validator

Vec3: TypeAlias = tuple[float, float, float]


class KeplerElements(BaseModel):
    """Classical Keplerian elements.

    ``a_km`` is overloaded so the same model can represent all conics:

    - ``ecc < 1``: ``a_km > 0`` is the semi-major axis
    - ``ecc == 1``: ``a_km > 0`` is the periapsis radius
    - ``ecc > 1``: ``a_km < 0`` is the hyperbolic semi-major axis
    """

    a_km: FiniteFloat = Field(
        description=(
            "Orbit size [km]. "
            "ecc < 1: semi-major axis (> 0); "
            "ecc == 1: periapsis radius (> 0); "
            "ecc > 1: hyperbolic semi-major axis (< 0)."
        )
    )
    ecc: float = Field(
        ge=0,
        allow_inf_nan=False,
        description="Eccentricity (0 = circular, < 1 elliptical, = 1 parabolic, > 1 hyperbolic)",
    )
    inc_deg: float = Field(
        ge=0, le=180, allow_inf_nan=False, description="Inclination [deg]"
    )
    raan_deg: float = Field(
        ge=0,
        lt=360,
        allow_inf_nan=False,
        description="Right ascension of ascending node [deg]",
    )
    argp_deg: float = Field(
        ge=0, lt=360, allow_inf_nan=False, description="Argument of periapsis [deg]"
    )
    nu_deg: float = Field(
        ge=0,
        lt=360,
        allow_inf_nan=False,
        description="True anomaly [deg]. Hyperbolic orbits are limited to |nu| < arccos(-1/ecc).",
    )


class KeplerElementsInput(KeplerElements):
    """Input Keplerian elements with ``a_km`` / ``ecc`` consistency checks."""

    @model_validator(mode="after")
    def check_conic_consistency(self) -> "KeplerElementsInput":
        if self.ecc < 1 and self.a_km <= 0:
            raise ValueError(
                "Elliptical orbit (ecc < 1) requires a_km > 0 (semi-major axis)."
            )
        if self.ecc == 1 and self.a_km <= 0:
            raise ValueError(
                "Parabolic orbit (ecc == 1) requires a_km > 0 (periapsis radius)."
            )
        if self.ecc > 1 and self.a_km >= 0:
            raise ValueError(
                "Hyperbolic orbit (ecc > 1) requires a_km < 0 (semi-major axis)."
            )
        return self


class KeplerRequest(BaseModel):
    """Request to convert Keplerian elements to ECI state vectors."""

    body: str = Field(min_length=1, description="Central body name (case-insensitive)")
    elements: KeplerElementsInput


class ECIRequest(BaseModel):
    """Request to convert ECI state vectors to Keplerian elements."""

    body: str = Field(min_length=1, description="Central body name (case-insensitive)")
    position_km: Vec3 = Field(description="ECI position vector [km]")
    velocity_km_s: Vec3 = Field(description="ECI velocity vector [km/s]")


class ECIResponse(BaseModel):
    """ECI state vectors and derived scalar quantities."""

    frame: Literal["ECI"] = "ECI"
    position_km: Vec3
    velocity_km_s: Vec3
    radius_km: FiniteFloat
    altitude_km: FiniteFloat | None
    speed_km_s: FiniteFloat
    specific_angular_momentum_km2_s: FiniteFloat
    specific_energy_km2_s2: FiniteFloat


class DerivedOrbit(BaseModel):
    period_s: FiniteFloat | None = Field(
        description="Orbital period [s] (None for open orbits)"
    )
    periapsis_altitude_km: FiniteFloat | None
    apoapsis_altitude_km: FiniteFloat | None = Field(
        description="None for parabolic and hyperbolic orbits"
    )
    specific_energy_km2_s2: FiniteFloat


class OrbitFlags(BaseModel):
    is_circular: bool
    is_equatorial: bool
    raan_defined: bool
    argp_defined: bool


class KeplerResponse(BaseModel):
    """Keplerian elements recovered from an ECI state, plus diagnostics."""

    frame: Literal["Kepler"] = "Kepler"
    elements: KeplerElements
    derived: DerivedOrbit
    flags: OrbitFlags
    regime: str | None = None
    p: FiniteFloat | None = Field(
        default=None, description="Semi-latus rectum [km] (always defined)"
    )
    lon_periapsis: FiniteFloat | None = None
    arg_latitude: FiniteFloat | None = None
    true_longitude: FiniteFloat | None = None
