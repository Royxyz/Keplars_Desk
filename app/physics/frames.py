import numpy as np
from scipy.spatial.transform import Rotation

from app.exceptions import PhysicsError
from app.schemas.frames import (
    DerivedOrbit,
    ECIResponse,
    KeplerElements,
    KeplerResponse,
    OrbitFlags,
)


def _rad_to_wrapped_deg(angle_rad: float) -> float:
    deg = float(np.degrees(angle_rad) % 360.0)
    return 0.0 if deg >= 360.0 or deg == 0.0 else deg


def eci_to_kepler(
    r_eci,
    v_eci,
    mu: float,
    R: float | None = None,
    tol_e: float = 1e-9,
    tol_i: float = 1e-9,
    tol_h: float = 1e-12,
) -> KeplerResponse:
    if mu <= 0.0:
        raise PhysicsError(
            detail={"msg": f"Gravitational parameter mu must be positive, got {mu}."}
        )

    r = np.asarray(r_eci, dtype=float)
    v = np.asarray(v_eci, dtype=float)
    if r.shape != (3,) or v.shape != (3,):
        raise PhysicsError(
            detail={"msg": "Position and velocity vectors must be 3-dimensional."}
        )

    r_norm = float(np.linalg.norm(r))
    v_norm = float(np.linalg.norm(v))
    if r_norm == 0.0:
        raise PhysicsError(detail={"msg": "Position vector cannot be the zero vector."})

    h = np.cross(r, v)
    h_norm = float(np.linalg.norm(h))
    if h_norm == 0.0 or h_norm <= tol_h * r_norm * v_norm:
        raise PhysicsError(
            detail={"msg": "Rectilinear (radial) trajectory: angular momentum h = 0."}
        )

    h_hat = h / h_norm
    p = h_norm**2 / mu

    n = np.array([-h[1], h[0], 0.0])
    n_norm = float(np.linalg.norm(n))

    sin_i = n_norm / h_norm
    cos_i = float(h_hat[2])
    inc = float(np.arctan2(sin_i, cos_i))

    e_vec = np.cross(v, h) / mu - r / r_norm
    e = float(np.linalg.norm(e_vec))

    energy = float(0.5 * v_norm**2 - mu / r_norm)
    is_parabolic = abs(e - 1.0) < tol_e or energy == 0.0
    if is_parabolic:
        e = 1.0
        a = np.inf
    else:
        a = float(-mu / (2.0 * energy))

    is_equatorial = sin_i < tol_i
    is_circular = e < tol_e
    is_retrograde = cos_i < 0.0

    conic = "parabolic" if is_parabolic else ("hyperbolic" if e > 1.0 else "elliptical")
    aux_deg: dict[str, float] = {}

    if not is_equatorial and not is_circular:
        regime = "general" if conic == "elliptical" else conic
        n_hat = n / n_norm
        e_hat = e_vec / e

        raan = float(np.arctan2(n_hat[1], n_hat[0]))
        argp = float(
            np.arctan2(
                np.dot(e_hat, np.cross(h_hat, n_hat)),
                np.dot(e_hat, n_hat),
            )
        )
        nu = float(
            np.arctan2(
                np.dot(r, np.cross(h_hat, e_hat)),
                np.dot(r, e_hat),
            )
        )
    elif is_equatorial and not is_circular:
        regime = f"{conic}_equatorial"
        e_hat = e_vec / e
        inc = np.pi if is_retrograde else 0.0
        raan = 0.0

        lon_peri = float(np.arctan2(e_hat[1], e_hat[0]))
        aux_deg["lon_periapsis"] = _rad_to_wrapped_deg(lon_peri)

        argp = -lon_peri if is_retrograde else lon_peri
        nu = float(
            np.arctan2(
                np.dot(r, np.cross(h_hat, e_hat)),
                np.dot(r, e_hat),
            )
        )
    elif not is_equatorial and is_circular:
        regime = "circular_inclined"
        n_hat = n / n_norm
        e = 0.0
        raan = float(np.arctan2(n_hat[1], n_hat[0]))
        argp = 0.0

        u = float(
            np.arctan2(
                np.dot(r, np.cross(h_hat, n_hat)),
                np.dot(r, n_hat),
            )
        )
        aux_deg["arg_latitude"] = _rad_to_wrapped_deg(u)
        nu = u
    else:
        regime = "circular_equatorial"
        e = 0.0
        inc = np.pi if is_retrograde else 0.0
        raan = 0.0
        argp = 0.0

        true_lon = float(np.arctan2(r[1], r[0]))
        aux_deg["true_longitude"] = _rad_to_wrapped_deg(true_lon)

        nu = -true_lon if is_retrograde else true_lon

    is_bound = np.isfinite(a) and a > 0.0 and e < 1.0

    peri_alt = float(p / (1.0 + e) - R) if R is not None else None
    apo_alt = float(a * (1.0 + e) - R) if (R is not None and is_bound) else None
    period = float(2.0 * np.pi * np.sqrt(a**3 / mu)) if is_bound else None

    derived = DerivedOrbit(
        specific_energy_km2_s2=energy,
        period_s=period,
        periapsis_altitude_km=peri_alt,
        apoapsis_altitude_km=apo_alt,
    )

    flags = OrbitFlags(
        is_circular=bool(is_circular),
        is_equatorial=bool(is_equatorial),
        raan_defined=not is_equatorial,
        argp_defined=not is_circular,
    )

    elements = KeplerElements(
        a_km=float(a),
        ecc=float(e),
        inc_deg=float(np.clip(np.degrees(inc), 0.0, 180.0)),
        raan_deg=_rad_to_wrapped_deg(raan),
        argp_deg=_rad_to_wrapped_deg(argp),
        nu_deg=_rad_to_wrapped_deg(nu),
    )

    return KeplerResponse(
        elements=elements,
        derived=derived,
        flags=flags,
        regime=regime,
        p=float(p),
        lon_periapsis=aux_deg.get("lon_periapsis"),
        arg_latitude=aux_deg.get("arg_latitude"),
        true_longitude=aux_deg.get("true_longitude"),
    )


def kepler_to_eci(
    elements: KeplerElements,
    mu: float,
    R: float | None = None,
    tol_e: float = 1e-9,
) -> ECIResponse:
    if mu <= 0.0:
        raise PhysicsError(
            detail={"msg": f"Gravitational parameter mu must be positive, got {mu}."}
        )

    a = elements.a_km
    e = elements.ecc
    inc = np.radians(elements.inc_deg)
    raan = np.radians(elements.raan_deg)
    argp = np.radians(elements.argp_deg)
    nu = np.radians(elements.nu_deg)

    if e < 0.0:
        raise PhysicsError(
            detail={"msg": f"Eccentricity e must be non-negative, got {e}."}
        )
    if a is None or abs(e - 1.0) < tol_e:
        raise PhysicsError(
            detail={
                "msg": "Parabolic case (e ≈ 1 or a is None) is not supported here. "
                "Parameterize with semi-latus rectum p directly."
            }
        )

    p = a * (1.0 - e**2)
    if p <= 0.0:
        raise PhysicsError(
            detail={
                "msg": f"Computed semi-latus rectum p = {p} must be positive "
                "(use a > 0 for e < 1 and a < 0 for e > 1)."
            }
        )

    cos_nu = float(np.cos(nu))
    sin_nu = float(np.sin(nu))
    denom = 1.0 + e * cos_nu
    if denom <= 0.0:
        max_nu_deg = float(np.degrees(np.arccos(-1.0 / e)))
        raise PhysicsError(
            detail={
                "msg": f"True anomaly {elements.nu_deg:.4f}° lies on or beyond the hyperbolic "
                f"asymptote (valid range for e={e} is |nu| < {max_nu_deg:.4f}°)."
            }
        )

    r = p / denom
    r_pqw = np.array([r * cos_nu, r * sin_nu, 0.0])
    v_pqw = np.sqrt(mu / p) * np.array([-sin_nu, e + cos_nu, 0.0])

    rot = Rotation.from_euler("ZXZ", [raan, inc, argp])
    r_eci = rot.apply(r_pqw)
    v_eci = rot.apply(v_pqw)

    radius = float(np.linalg.norm(r_eci))
    speed = float(np.linalg.norm(v_eci))
    h_vec = np.cross(r_eci, v_eci)
    h_mag = float(np.linalg.norm(h_vec))
    energy = float(0.5 * speed**2 - mu / radius)
    altitude = float(radius - R) if R is not None else None

    return ECIResponse(
        position_km=r_eci.tolist(),
        velocity_km_s=v_eci.tolist(),
        radius_km=radius,
        altitude_km=altitude,
        speed_km_s=speed,
        specific_angular_momentum_km2_s=h_mag,
        specific_energy_km2_s2=energy,
    )
