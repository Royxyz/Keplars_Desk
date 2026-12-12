import numpy as np


def get_surface_gravity(mu: float, radius: float) -> float:
    return mu / radius**2

def get_escape_velocity(mu: float, radius: float) -> float:
    return np.sqrt(2 * mu / radius)

def get_sync_radius(mu: float, period: float) -> float:
    return np.cbrt((mu * period**2)/(4 * np.pi**2))