from pydantic import BaseModel, Field, FiniteFloat


class OrbitRequest(BaseModel):
    body_name: str = Field(min_length=1)
    a_km: float = Field(gt=0, allow_inf_nan=False)
    ecc: float = Field(ge=0.0, lt=1.0, allow_inf_nan=False)


class OrbitResponse(BaseModel):
    period: FiniteFloat
    periapsis: FiniteFloat
    apoapsis: FiniteFloat
    periapsis_altitude: FiniteFloat
    apoapsis_altitude: FiniteFloat
    specific_mech_energy: FiniteFloat
    specific_ang_momentum: FiniteFloat
    mean_motion: FiniteFloat
    v_apoapsis: FiniteFloat
    v_periapsis: FiniteFloat


class VisVivaRequest(BaseModel):
    body_name: str = Field(min_length=1)
    a_km: float = Field(gt=0, allow_inf_nan=False)
    radius: float = Field(gt=0, allow_inf_nan=False)


class VisVivaResponse(BaseModel):
    orbital_speed_km_s: FiniteFloat


class EscapeResponse(BaseModel):
    escape_velocity_km_s: FiniteFloat
    orbital_speed_km_s: FiniteFloat
    escape_delta_v_km_s: FiniteFloat
