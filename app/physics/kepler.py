import numpy as np


def get_surface_gravity(mu: float, radius: float) -> float:
    return mu / np.pow(radius, 2)


def get_escape_velocity(mu: float, radius: float) -> float:
    return np.sqrt(2 * mu / radius)


def get_sync_radius(mu: float, period: float) -> float:
    return np.cbrt((mu * np.pow(period, 2)) / (4 * np.pi**2))


class Orbit:
    body_radius: float
    body_mu: float
    a: float
    ecc: float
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

    def __init__(self, radius: float, mu: float, a: float, ecc: float) -> None:
        self.body_radius = radius
        self.body_mu = mu
        self.a = a
        self.ecc = ecc
        self.period = 2 * np.pi * np.sqrt(np.pow(a, 3) / mu)
        self.apoapsis = a * (1 + ecc)
        self.periapsis = a * (1 - ecc)
        self.apoapsis_altitude = a * (1 + ecc) - radius
        self.periapsis_altitude = a * (1 - ecc) - radius
        self.specific_mech_energy = -(0.5 * mu / a)
        self.specific_ang_momentum = np.sqrt(mu * a * (1 - np.pow(ecc, 2)))
        self.mean_motion = np.sqrt(mu / np.pow(a, 3))
        self.v_apoapsis = np.sqrt((mu / a) * (1 - ecc) / (1 + ecc))
        self.v_periapsis = np.sqrt((mu / a) * (1 + ecc) / (1 - ecc))

    def get_orbital_speed(self, radius: float):
        return np.sqrt(self.body_mu * ((2 / radius) - (1 / self.a)))

    def get_escape_speed(self, radius: float):
        return np.sqrt(2 * self.body_mu / radius) - self.get_orbital_speed(radius)
