import math

from app.exceptions import NoConvergence
from app.physics import vec3
from app.physics.frames import eci_to_kepler, kepler_to_eci
from app.schemas.orbits import KeplerElementsInput, PropagateResponse


def stumpff_c_s(z: float) -> tuple[float, float]:
    if z > 0.1:
        sqrt_z = math.sqrt(z)
        c = (1.0 - math.cos(sqrt_z)) / z
        s = (sqrt_z - math.sin(sqrt_z)) / (sqrt_z * z)
    elif z < -0.1:
        sqrt_neg_z = math.sqrt(-z)
        c = (math.cosh(sqrt_neg_z) - 1.0) / (-z)
        s = (math.sinh(sqrt_neg_z) - sqrt_neg_z) / (sqrt_neg_z * (-z))
    else:
        c = 0.5 - z * (
            1.0 / 24.0
            - z
            * (
                1.0 / 720.0
                - z * (1.0 / 40320.0 - z * (1.0 / 3628800.0 - z / 479001600.0))
            )
        )
        s = 1.0 / 6.0 - z * (
            1.0 / 120.0
            - z
            * (
                1.0 / 5040.0
                - z * (1.0 / 362880.0 - z * (1.0 / 39916800.0 - z / 6227020800.0))
            )
        )
    return c, s


def solve_chi_laguerre(
    dt: float,
    r0_mag: float,
    vr0: float,
    alpha: float,
    mu: float,
    n: int = 5,
    tol: float = 1e-12,
    max_iter: int = 50,
) -> float:
    if dt == 0.0:
        return 0.0

    sqrt_mu = math.sqrt(mu)
    sqrt_mu_dt = sqrt_mu * dt
    r0_vr0_over_sqrt_mu = (r0_mag * vr0) / sqrt_mu
    one_minus_alpha_r0 = 1.0 - alpha * r0_mag

    if alpha > 1e-6:
        chi = sqrt_mu_dt * alpha
    elif alpha < -1e-6:
        a = 1.0 / alpha
        sign_dt = math.copysign(1.0, dt)
        denom_arg = r0_mag * vr0 + sign_dt * math.sqrt(-mu * a) * one_minus_alpha_r0
        arg = (-2.0 * mu * alpha * dt) / denom_arg if denom_arg != 0.0 else 0.0
        if arg > 1.0:
            chi = sign_dt * math.sqrt(-a) * math.log(arg)
        else:
            chi = sqrt_mu_dt / r0_mag
    else:
        chi_lin = sqrt_mu_dt / r0_mag
        chi_cub = math.copysign((6.0 * abs(sqrt_mu_dt)) ** (1.0 / 3.0), dt)
        chi = chi_cub if abs(chi_lin) > abs(chi_cub) else chi_lin

    f_tol = tol * abs(sqrt_mu_dt)

    for _ in range(max_iter):
        chi2 = chi * chi
        z = alpha * chi2
        c, s = stumpff_c_s(z)

        f = (
            r0_vr0_over_sqrt_mu * chi2 * c
            + one_minus_alpha_r0 * (chi2 * chi) * s
            + r0_mag * chi
            - sqrt_mu_dt
        )
        if abs(f) <= f_tol:
            return chi

        f1 = (
            r0_vr0_over_sqrt_mu * chi * (1.0 - z * s)
            + one_minus_alpha_r0 * chi2 * c
            + r0_mag
        )

        f2 = r0_vr0_over_sqrt_mu * (1.0 - z * c) + one_minus_alpha_r0 * chi * (
            1.0 - z * s
        )

        disc = max(0.0, (n - 1) * ((n - 1) * (f1 * f1) - n * f * f2))
        denom = f1 + math.copysign(math.sqrt(disc), f1)
        if denom == 0.0:
            break

        step = (n * f) / denom
        chi -= step

        if abs(step) <= tol * abs(chi):
            return chi

    raise NoConvergence(
        detail={
            "msg": f"Laguerre universal anomaly solver failed to converge in {max_iter} iterations."
        }
    )


def propagate_orbit(
    elements: KeplerElementsInput,
    mu: float,
    R: float,
    dt_s: float,
    tol: float = 1e-12,
) -> PropagateResponse:
    eci_vectors = kepler_to_eci(elements=elements, mu=mu, R=R, tol_e=tol)
    r0 = eci_vectors.position_km
    v0 = eci_vectors.velocity_km_s

    r0_mag = vec3.norm(r0)
    v0_mag = vec3.norm(v0)
    v_r0 = vec3.dot(r0, v0) / r0_mag
    sqrt_mu = math.sqrt(mu)

    alpha = (2.0 / r0_mag) - (v0_mag * v0_mag) / mu

    if elements.ecc < 1.0 and alpha > 0.0:
        period = math.tau / (sqrt_mu * (alpha**1.5))
        orbits_completed = int(dt_s / period)
        dt_eff = math.fmod(dt_s, period)
    else:
        orbits_completed = 0
        dt_eff = dt_s

    if (elements.ecc - tol) < 0.0:
        chi = sqrt_mu * dt_eff / r0_mag
    else:
        chi = solve_chi_laguerre(
            dt=dt_eff,
            r0_mag=r0_mag,
            vr0=v_r0,
            alpha=alpha,
            mu=mu,
            tol=tol,
        )

    chi2 = chi * chi
    z = alpha * chi2
    c, s = stumpff_c_s(z)

    f = 1.0 - (chi2 / r0_mag) * c
    g = (
        r0_mag * chi * (1.0 - z * s) + ((r0_mag * v_r0) / sqrt_mu) * chi2 * c
    ) / sqrt_mu

    r = (
        f * r0[0] + g * v0[0],
        f * r0[1] + g * v0[1],
        f * r0[2] + g * v0[2],
    )
    r_mag = math.hypot(*r)

    fdot = (sqrt_mu / (r_mag * r0_mag)) * chi * (z * s - 1.0)
    gdot = 1.0 - (chi2 / r_mag) * c

    v = (
        fdot * r0[0] + gdot * v0[0],
        fdot * r0[1] + gdot * v0[1],
        fdot * r0[2] + gdot * v0[2],
    )

    new_elements = eci_to_kepler(r, v, mu, R)

    return PropagateResponse(
        new_kepler_elements=new_elements.elements,
        orbits_completed=orbits_completed,
        r_vec_km=r,
        v_vec_km_s=v,
    )
