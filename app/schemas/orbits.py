from pydantic import BaseModel, Field, FiniteFloat

from app.schemas.frames import KeplerElements, KeplerElementsInput, Vec3


class OrbitRequest(BaseModel):
    """Elliptical orbit for property calculations (ecc < 1 only)."""

    body: str = Field(min_length=1, description="Central body name (case-insensitive)")
    a_km: float = Field(gt=0, allow_inf_nan=False, description="Semi-major axis [km]")
    ecc: float = Field(
        ge=0.0, lt=1.0, allow_inf_nan=False, description="Eccentricity (must be < 1)"
    )


class OrbitResponse(BaseModel):
    """Derived properties of an elliptical orbit."""

    period: FiniteFloat = Field(description="Orbital period [s]")
    periapsis: FiniteFloat = Field(description="Periapsis radius [km]")
    apoapsis: FiniteFloat = Field(description="Apoapsis radius [km]")
    periapsis_altitude: FiniteFloat = Field(description="Periapsis altitude [km]")
    apoapsis_altitude: FiniteFloat = Field(description="Apoapsis altitude [km]")
    specific_mech_energy: FiniteFloat = Field(
        description="Specific mechanical energy [km²/s²]"
    )
    specific_ang_momentum: FiniteFloat = Field(
        description="Specific angular momentum [km²/s]"
    )
    mean_motion: FiniteFloat = Field(description="Mean motion [rad/s]")
    v_apoapsis: FiniteFloat = Field(description="Speed at apoapsis [km/s]")
    v_periapsis: FiniteFloat = Field(description="Speed at periapsis [km/s]")


class VisVivaRequest(BaseModel):
    """Vis-viva speed calculation (elliptical orbits)."""

    body: str = Field(min_length=1, description="Central body name (case-insensitive)")
    a_km: float = Field(gt=0, allow_inf_nan=False, description="Semi-major axis [km]")
    radius: float = Field(gt=0, allow_inf_nan=False, description="Current radius [km]")


class VisVivaResponse(BaseModel):
    orbital_speed_km_s: FiniteFloat = Field(description="Orbital speed [km/s]")


class EscapeResponse(BaseModel):
    """Delta-v required to escape from periapsis or current radius."""

    escape_velocity_km_s: FiniteFloat
    orbital_speed_km_s: FiniteFloat
    escape_delta_v_km_s: FiniteFloat


class PropagateRequest(BaseModel):
    """Two-body Keplerian propagation request.

    Supports elliptical, parabolic, and hyperbolic orbits via the
    overloaded ``a_km`` convention on ``KeplerElementsInput``.
    """

    body: str = Field(min_length=1, description="Central body name (case-insensitive)")
    elements_at_t0: KeplerElementsInput
    dt_s: FiniteFloat = Field(
        description="Propagation time step [s] (positive or negative)"
    )


class PropagateResponse(BaseModel):
    """Result of a two-body propagation.

    ``orbits_completed`` is 0 for parabolic and hyperbolic orbits.
    """

    new_kepler_elemements: KeplerElements = Field(
        description="Kepler elements after propagation [deg]",
    )
    orbits_completed: int = Field(
        ge=0,
        allow_inf_nan=False,
        description="Full orbits completed(-ve for -ve dt_s, 0 for open orbits)",
    )
    r_vec_km: Vec3
    v_vec_km_s: Vec3
