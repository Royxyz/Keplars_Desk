import math

from app.exceptions import NoConvergence, PhysicsError
from app.physics.frames import kepler_to_eci
from app.schemas.orbits import KeplerElements, PropagateResponse


def solve_kepler(
    mean_anomaly_rad: float, ecc: float, tol: float = 1e-10, max_iter: int = 15
) -> float:
    if not 0.0 <= ecc < 1.0:
        raise PhysicsError(detail={"msg": f"Eccentricity must be in [0, 1), got {ecc}"})

    M = mean_anomaly_rad % math.tau
    if ecc == 0.0 or M == 0.0 or M == math.pi:
        return M

    sin_m = math.sin(M)
    sign = 1.0 if sin_m > 0.0 else (-1.0 if sin_m < 0.0 else 0.0)
    E = M + 0.85 * ecc * sign

    for _ in range(max_iter):
        s = ecc * math.sin(E)
        c = ecc * math.cos(E)

        f = E - s - M
        fp = 1.0 - c
        fpp = s
        fppp = c

        d1 = -f / fp
        d2 = -f / (fp + 0.5 * d1 * fpp)
        d3 = -f / (fp + 0.5 * d2 * fpp + d2 * d2 * fppp / 6.0)

        E += d3
        if abs(d3) < tol:
            return E

    raise NoConvergence(
        detail={
            "msg": f"Danby solver failed to converge for M={M:.6f}, e={ecc} in {max_iter} iterations"
        }
    )


def E_to_nu(E: float, ecc: float):
    return (
        2.0
        * math.atan2(
            math.sqrt(1.0 + ecc) * math.sin(E / 2.0),
            math.sqrt(1.0 - ecc) * math.cos(E / 2.0),
        )
        % math.tau
    )


def nu_to_M(nu: float, ecc: float):
    E = math.atan2(math.sqrt(1 - ecc**2) * math.sin(nu), ecc + math.cos(nu))
    return E - ecc * math.sin(E)


def propagate_orbit(
    elements: KeplerElements,
    body_mu: float,
    body_R: float,
    dt_s: float,
    tol: float = 1e-10,
):

    if elements.ecc > 1:
        raise PhysicsError(detail={"msg": "The orbit must parabolic (0 <= ecc < 1)"})

    M0 = nu_to_M(math.radians(elements.nu_deg), elements.ecc) % math.tau

    period = math.tau * math.sqrt(elements.a_km**3 / body_mu)
    orbits_completed = abs(dt_s / period)
    mean_motion = math.tau / period

    M1 = M0 + mean_motion * dt_s

    if (elements.ecc - tol) < 0:
        return PropagateResponse(
            new_nu_deg=M1,
            orbits_completed=orbits_completed,
            r_vec_km=kepler_to_eci(elements, body_mu, body_R, tol_e=tol).position_km,
            v_vec_km_s=kepler_to_eci(
                elements, body_mu, body_R, tol_e=tol
            ).velocity_km_s,
        )

    E1 = solve_kepler(M1, elements.ecc, tol, 15)
    new_nu_deg = math.degrees(E_to_nu(E1, elements.ecc))

    elements.nu_deg = new_nu_deg

    return PropagateResponse(
        new_nu_deg=new_nu_deg,
        orbits_completed=orbits_completed,
        r_vec_km=kepler_to_eci(elements, body_mu, body_R, tol_e=tol).position_km,
        v_vec_km_s=kepler_to_eci(elements, body_mu, body_R, tol_e=tol).velocity_km_s,
    )
