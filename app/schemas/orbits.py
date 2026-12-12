from pydantic import BaseModel, ConfigDict, Field


class OrbitResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, extra="ignore")

    period: float
    periapsis: float
    apoapsis: float
    periapsis_altitude: float
    apoapsis_altitude: float
    specific_mech_energy: float
    specific_ang_momentum: float
    mean_motion: float
    v_apoapsis: float
    v_periapsis: float


class OrbitRequest(BaseModel):
    body_name: str
    a_km: float
    ecc: float = Field(ge=0.0, lt=1)
    radius: float


class VisVivaRequest(BaseModel):
    body_name: str
    a_km: float
    radius: float
