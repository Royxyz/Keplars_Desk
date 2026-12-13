from typing import Annotated, Literal

from pydantic import BaseModel, Field, FiniteFloat, model_validator

Vec3 = Annotated[list[FiniteFloat], Field(min_length=3, max_length=3)]


class KeplerElements(BaseModel):
    a_km: FiniteFloat
    ecc: float = Field(ge=0, allow_inf_nan=False)
    inc_deg: float = Field(ge=0, le=180, allow_inf_nan=False)
    raan_deg: float = Field(ge=0, lt=360, allow_inf_nan=False)
    argp_deg: float = Field(ge=0, lt=360, allow_inf_nan=False)
    nu_deg: float = Field(ge=0, lt=360, allow_inf_nan=False)


class KeplerElementsInput(KeplerElements):
    a_km: FiniteFloat
    ecc: float = Field(ge=0, allow_inf_nan=False)

    @model_validator(mode="after")
    def check_conic_consistency(self) -> "KeplerElementsInput":
        if self.ecc < 1 and self.a_km <= 0:
            raise ValueError("Elliptical orbit (ecc < 1) requires a_km > 0.")
        if self.ecc > 1 and self.a_km >= 0:
            raise ValueError("Hyperbolic orbit (ecc > 1) requires a_km < 0.")
        if self.ecc == 1:
            raise ValueError(
                "Parabolic orbit (ecc = 1) requires semi-latus rectum p instead of a_km."
            )
        return self


class KeplerRequest(BaseModel):
    body: str = Field(min_length=1)
    elements: KeplerElementsInput


class ECIRequest(BaseModel):
    body: str = Field(min_length=1)
    position_km: Vec3
    velocity_km_s: Vec3


class ECIResponse(BaseModel):
    frame: Literal["ECI"] = "ECI"
    position_km: Vec3
    velocity_km_s: Vec3
    radius_km: FiniteFloat
    altitude_km: FiniteFloat | None
    speed_km_s: FiniteFloat
    specific_angular_momentum_km2_s: FiniteFloat
    specific_energy_km2_s2: FiniteFloat


class DerivedOrbit(BaseModel):
    period_s: FiniteFloat | None
    periapsis_altitude_km: FiniteFloat | None
    apoapsis_altitude_km: FiniteFloat | None
    specific_energy_km2_s2: FiniteFloat


class OrbitFlags(BaseModel):
    is_circular: bool
    is_equatorial: bool
    raan_defined: bool
    argp_defined: bool


class KeplerResponse(BaseModel):
    frame: Literal["Kepler"] = "Kepler"
    elements: KeplerElements
    derived: DerivedOrbit
    flags: OrbitFlags
    regime: str | None = None
    p: FiniteFloat | None = None
    lon_periapsis: FiniteFloat | None = None
    arg_latitude: FiniteFloat | None = None
    true_longitude: FiniteFloat | None = None
