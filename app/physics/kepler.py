import math

from app.exceptions import PhysicsError
from app.schemas.orbits import EscapeResponse, OrbitResponse, VisVivaResponse


def get_surface_gravity(mu: float, radius: float) -> float:
    if mu <= 0.0 or radius <= 0.0:
        raise PhysicsError(detail={"msg": "mu and radius must be positive."})
    return mu / (radius**2)


def get_escape_velocity(mu: float, radius: float) -> float:
    if mu <= 0.0 or radius <= 0.0:
        raise PhysicsError(detail={"msg": "mu and radius must be positive."})
    return math.sqrt(2.0 * mu / radius)


def get_sync_radius(mu: float, period: float) -> float:
    if mu <= 0.0 or period == 0.0:
        raise PhysicsError(
            detail={"msg": "mu must be positive and period must be non-zero."}
        )
    return math.cbrt((mu * (period**2)) / (4.0 * math.pi**2))


def compute_orbit_properties(
    mu: float,
    body_radius: float,
    a_km: float,
    ecc: float,
) -> OrbitResponse:
    if mu <= 0.0 or body_radius <= 0.0:
        raise PhysicsError(detail={"msg": "Body mu and radius must be positive."})
    if a_km <= 0.0:
        raise PhysicsError(
            detail={"msg": f"Semi-major axis a_km must be positive, got {a_km}."}
        )
    if not (0.0 <= ecc < 1.0):
        raise PhysicsError(
            detail={"msg": f"Eccentricity must satisfy 0 <= ecc < 1, got {ecc}."}
        )

    periapsis = a_km * (1.0 - ecc)
    apoapsis = a_km * (1.0 + ecc)

    return OrbitResponse(
        period=2.0 * math.pi * math.sqrt((a_km**3) / mu),
        periapsis=periapsis,
        apoapsis=apoapsis,
        periapsis_altitude=periapsis - body_radius,
        apoapsis_altitude=apoapsis - body_radius,
        specific_mech_energy=-0.5 * mu / a_km,
        specific_ang_momentum=math.sqrt(mu * a_km * (1.0 - ecc**2)),
        mean_motion=math.sqrt(mu / (a_km**3)),
        v_apoapsis=math.sqrt((mu / a_km) * (1.0 - ecc) / (1.0 + ecc)),
        v_periapsis=math.sqrt((mu / a_km) * (1.0 + ecc) / (1.0 - ecc)),
    )


def compute_orbital_speed(
    mu: float,
    a_km: float,
    radius_km: float,
) -> float:
    if mu <= 0.0 or radius_km <= 0.0:
        raise PhysicsError(detail={"msg": "mu and radius must be positive."})
    if a_km == 0.0:
        raise PhysicsError(detail={"msg": "Semi-major axis a_km cannot be zero."})

    term = (2.0 / radius_km) - (1.0 / a_km)
    if term < 0.0:
        raise PhysicsError(
            detail={
                "msg": f"Radius {radius_km} km exceeds the maximum reachable distance "
                f"(2a = {2.0 * a_km} km) for semi-major axis {a_km} km."
            }
        )

    return math.sqrt(mu * term)


def compute_vis_viva(mu: float, a_km: float, radius_km: float) -> VisVivaResponse:
    return VisVivaResponse(
        orbital_speed_km_s=compute_orbital_speed(mu, a_km, radius_km)
    )


def compute_escape(mu: float, a_km: float, radius_km: float) -> EscapeResponse:
    v_esc = get_escape_velocity(mu, radius_km)
    v_orb = compute_orbital_speed(mu, a_km, radius_km)
    return EscapeResponse(
        escape_velocity_km_s=v_esc,
        orbital_speed_km_s=v_orb,
        escape_delta_v_km_s=max(0.0, v_esc - v_orb),
    )
