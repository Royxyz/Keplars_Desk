import math
from typing import TypeAlias

Vec3: TypeAlias = tuple[float, float, float]


def add(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def sub(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def scale(v: Vec3, scalar: float) -> Vec3:
    return (v[0] * scalar, v[1] * scalar, v[2] * scalar)


def negate(v: Vec3) -> Vec3:
    return (-v[0], -v[1], -v[2])


def norm(v: Vec3) -> float:
    return math.hypot(*v)


def norm_sq(v: Vec3) -> float:
    return v[0] * v[0] + v[1] * v[1] + v[2] * v[2]


def dist(a: Vec3, b: Vec3) -> float:
    return math.dist(a, b)


def normalize(v: Vec3, tol: float = 1e-12) -> Vec3:
    mag = math.hypot(*v)
    if mag <= tol:
        raise ValueError(f"Cannot normalize near-zero vector: {v}")
    inv = 1.0 / mag
    return (v[0] * inv, v[1] * inv, v[2] * inv)


def dot(a: Vec3, b: Vec3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a: Vec3, b: Vec3) -> Vec3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def angle_between(a: Vec3, b: Vec3, tol: float = 1e-12) -> float:
    mag_a = math.hypot(*a)
    mag_b = math.hypot(*b)
    if mag_a <= tol or mag_b <= tol:
        raise ValueError("Cannot compute angle with a zero-length vector.")
    cos_theta = max(-1.0, min(1.0, dot(a, b) / (mag_a * mag_b)))
    return math.acos(cos_theta)


def project(a: Vec3, onto: Vec3, tol: float = 1e-12) -> Vec3:
    denom = norm_sq(onto)
    if denom <= tol * tol:
        raise ValueError("Cannot project onto a near-zero vector.")
    return scale(onto, dot(a, onto) / denom)


def is_zero(v: Vec3, abs_tol: float = 1e-12) -> bool:
    return (
        math.isclose(v[0], 0.0, abs_tol=abs_tol)
        and math.isclose(v[1], 0.0, abs_tol=abs_tol)
        and math.isclose(v[2], 0.0, abs_tol=abs_tol)
    )


def is_close(a: Vec3, b: Vec3, rel_tol: float = 1e-9, abs_tol: float = 1e-12) -> bool:
    return (
        math.isclose(a[0], b[0], rel_tol=rel_tol, abs_tol=abs_tol)
        and math.isclose(a[1], b[1], rel_tol=rel_tol, abs_tol=abs_tol)
        and math.isclose(a[2], b[2], rel_tol=rel_tol, abs_tol=abs_tol)
    )
