import math
from typing import Literal, overload

from app.config import constants
from app.exceptions import PhysicsError
from app.schemas.propulsion import (
    BurnTimeRequest,
    BurnTimeResponse,
    DeltaVRequest,
    DeltaVResponse,
    GravityLossEstimate,
    PropellantRequest,
    PropellantResponse,
    RocketEqRequest,
    RocketEqResponse,
)

G0_KM_S2 = constants.g0_km_s2


@overload
def rocket_equation(data: DeltaVRequest) -> DeltaVResponse: ...
@overload
def rocket_equation(data: PropellantRequest) -> PropellantResponse: ...


def rocket_equation(data: RocketEqRequest) -> RocketEqResponse:
    v_exhaust_km_s = data.isp_s * G0_KM_S2

    if isinstance(data, DeltaVRequest):
        if data.m0_kg < data.mf_kg:
            raise PhysicsError(
                detail={"msg": "m0_kg must be greater than or equal to mf_kg"}
            )
        delta_v_km_s = v_exhaust_km_s * math.log(data.m0_kg / data.mf_kg)
        return DeltaVResponse(
            result_type="delta_v",
            delta_v_km_s=delta_v_km_s,
        )

    if v_exhaust_km_s <= 0:
        raise PhysicsError(detail={"msg": "isp_s must be positive"})

    mf_kg = data.m0_kg * math.exp(-data.delta_v_km_s / v_exhaust_km_s)
    propellant_kg = data.m0_kg - mf_kg

    if propellant_kg < 0:
        raise PhysicsError(detail={"msg": "computed propellant mass is negative"})

    return PropellantResponse(
        result_type="propellant_mass",
        propellant_mass_kg=propellant_kg,
    )


def compute_burn_time(
    data: BurnTimeRequest, local_gravity_km_s2: float = 0.0
) -> BurnTimeResponse:
    if local_gravity_km_s2 < 0.0:
        raise PhysicsError(detail={"msg": "local_gravity_km_s2 must be >= 0"})

    exhaust_vel_km_s = data.isp_s * G0_KM_S2

    mass_ratio = math.exp(-data.dv_km_s / exhaust_vel_km_s)
    final_mass_kg = data.mass_kg * mass_ratio
    propellant_used_kg = data.mass_kg - final_mass_kg

    mass_flow_rate_kg_s = data.thrust_kn / exhaust_vel_km_s
    burn_time_s = propellant_used_kg / mass_flow_rate_kg_s

    initial_accel_km_s2 = data.thrust_kn / data.mass_kg
    final_accel_km_s2 = data.thrust_kn / final_mass_kg

    if data.burn_arc_rad > 0.0:
        half_arc = 0.5 * data.burn_arc_rad
        steering_arc_loss_factor = math.sin(half_arc) / half_arc
    else:
        steering_arc_loss_factor = 1.0

    if data.flight_path_angle_deg != 0.0 and local_gravity_km_s2 > 0.0:
        fpa_rad = math.radians(data.flight_path_angle_deg)
        grav_loss_km_s = max(0.0, local_gravity_km_s2 * math.sin(fpa_rad) * burn_time_s)
        model: Literal["none", "constant_fpa_approx"] = "constant_fpa_approx"
        notes = (
            "Advisory constant-FPA gravity-loss estimate; not deducted from "
            "/burn fuel or contract scoring."
        )
    else:
        grav_loss_km_s = 0.0
        model = "none"
        notes = "Advisory only; not deducted from fuel in /burn or scored in contracts."

    gravity_loss = GravityLossEstimate(
        model=model,
        body_name=data.body_name,
        flight_path_angle_deg=data.flight_path_angle_deg,
        local_gravity_km_s2=local_gravity_km_s2,
        estimated_gravity_loss_km_s=grav_loss_km_s,
        effective_dv_with_gravity_loss_km_s=data.dv_km_s + grav_loss_km_s,
        steering_arc_loss_factor=steering_arc_loss_factor,
        notes=notes,
    )

    return BurnTimeResponse(
        burn_time_s=burn_time_s,
        propellant_used_kg=propellant_used_kg,
        final_mass_kg=final_mass_kg,
        mass_flow_rate_kg_s=mass_flow_rate_kg_s,
        initial_accel_km_s2=initial_accel_km_s2,
        final_accel_km_s2=final_accel_km_s2,
        exhaust_velocity_km_s=exhaust_vel_km_s,
        gravity_loss=gravity_loss,
    )
