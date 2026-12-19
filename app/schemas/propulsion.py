from typing import Annotated, Literal

from pydantic import BaseModel, Field, computed_field, model_validator


class DeltaVRequest(BaseModel):
    result_type: Literal["delta_v"]
    isp_s: float = Field(ge=0, allow_inf_nan=False)
    m0_kg: float = Field(ge=0, allow_inf_nan=False)
    mf_kg: float = Field(ge=0, allow_inf_nan=False)


class DeltaVResponse(BaseModel):
    result_type: Literal["delta_v"]
    delta_v_km_s: float = Field(ge=0, allow_inf_nan=False)


class PropellantRequest(BaseModel):
    result_type: Literal["propellant_mass"]
    isp_s: float = Field(ge=0, allow_inf_nan=False)
    m0_kg: float = Field(ge=0, allow_inf_nan=False)
    delta_v_km_s: float = Field(ge=0, allow_inf_nan=False)


class PropellantResponse(BaseModel):
    result_type: Literal["propellant_mass"]
    propellant_mass_kg: float = Field(ge=0, allow_inf_nan=False)


RocketEqRequest = Annotated[
    DeltaVRequest | PropellantRequest,
    Field(discriminator="result_type"),
]

RocketEqResponse = Annotated[
    DeltaVResponse | PropellantResponse,
    Field(discriminator="result_type"),
]


class BurnTimeRequest(BaseModel):
    thrust_kn: float = Field(..., gt=0, description="Constant engine thrust in kN")
    mass_kg: float = Field(..., gt=0, description="Initial spacecraft wet mass in kg")
    isp_s: float = Field(..., gt=0, description="Specific impulse in seconds")
    dv_km_s: float = Field(..., gt=0, description="Requested delta-v magnitude in km/s")
    body_name: str | None = Field(
        default=None,
        description="Optional central body name",
    )

    flight_path_angle_deg: float = Field(
        0.0,
        ge=-90.0,
        le=90.0,
        description="Angle above local horizontal; 0.0 for tangential orbital burns",
    )
    burn_arc_rad: float = Field(
        0.0,
        ge=0.0,
        description="Optional angular sweep during burn in rad (for finite-arc cosine loss)",
    )

    @model_validator(mode="after")
    def validate_loss_inputs(self) -> "BurnTimeRequest":
        if self.flight_path_angle_deg != 0.0 and self.body_name is None:
            raise ValueError("Provide body_name when flight_path_angle_deg is non-zero")
        return self


class GravityLossEstimate(BaseModel):
    model: Literal["none", "constant_fpa_approx"] = "none"
    body_name: str | None = None
    flight_path_angle_deg: float = 0.0
    local_gravity_km_s2: float = 0.0
    estimated_gravity_loss_km_s: float = 0.0
    effective_dv_with_gravity_loss_km_s: float
    steering_arc_loss_factor: float = Field(
        1.0,
        ge=0.0,
        le=1.0,
        description="Cosine/arc efficiency factor (1.0 = no steering arc penalty)",
    )
    notes: str


class BurnTimeResponse(BaseModel):
    burn_time_s: float = Field(..., ge=0)
    propellant_used_kg: float = Field(..., ge=0)
    final_mass_kg: float = Field(..., gt=0)
    mass_flow_rate_kg_s: float = Field(..., gt=0)
    initial_accel_km_s2: float = Field(..., gt=0)
    final_accel_km_s2: float = Field(..., gt=0)
    exhaust_velocity_km_s: float = Field(..., gt=0)
    gravity_loss: GravityLossEstimate

    @computed_field
    @property
    def dv_to_propellant_ratio_km_s_per_t(self) -> float:
        tons = self.propellant_used_kg / 1000.0
        return 0.0 if tons == 0.0 else self.final_mass_kg / tons
