"""Idempotent seeder for celestial bodies (full solar system).

Usage (from project root):
    python -m app.seed
or
    python seed.py
"""

from sqlalchemy import select

from app.db import Base, engine, get_db_context
from app.models import CelestialBody

# ---------------------------------------------------------------------------
# Real-life constants
# Sources: JPL DE440 (μ), NSSDC / IAU (radius, rotation), literature (J2, SOI)
# μ values are the most precise available (km³/s²).
# rotation_period_s is sidereal; negative = retrograde.
# atmosphere_height_km is a practical "above this is vacuum" value used for
# periapsis checks (Kármán-line style). Airless bodies = 0.
# soi_radius_km: planets relative to Sun; Moon relative to Earth.
# ---------------------------------------------------------------------------

BODIES: list[dict] = [
    # Sun
    {
        "name": "Sun",
        "mu_km3_s2": 1.32712440041e11,
        "radius_km": 695700.0,
        "rotation_period_s": 2.164e6,          # ~25.05 days at equator
        "j2": 0.0,
        "atmosphere_height_km": 0.0,
        "soi_radius_km": None,
    },
    # Mercury
    {
        "name": "Mercury",
        "mu_km3_s2": 22031.868551,
        "radius_km": 2440.53,
        "rotation_period_s": 58.6462 * 86400,
        "j2": 5.03e-5,
        "atmosphere_height_km": 0.0,
        "soi_radius_km": 112_000,
    },
    # Venus
    {
        "name": "Venus",
        "mu_km3_s2": 324858.592,
        "radius_km": 6051.8,
        "rotation_period_s": -243.018 * 86400,  # retrograde
        "j2": 4.46e-6,
        "atmosphere_height_km": 250.0,
        "soi_radius_km": 616_000,
    },
    # Earth
    {
        "name": "Earth",
        "mu_km3_s2": 398600.4418,               # classic high-precision value
        "radius_km": 6378.1366,
        "rotation_period_s": 86164.0905,        # sidereal day
        "j2": 1.08262668e-3,
        "atmosphere_height_km": 100.0,          # Kármán line
        "soi_radius_km": 925_000,
    },
    # Moon (SOI relative to Earth)
    {
        "name": "Moon",
        "mu_km3_s2": 4902.800118,
        "radius_km": 1737.4,
        "rotation_period_s": 27.321661 * 86400,
        "j2": 2.033e-4,
        "atmosphere_height_km": 0.0,
        "soi_radius_km": 66_100,
    },
    # Mars
    {
        "name": "Mars",
        "mu_km3_s2": 42828.375816,
        "radius_km": 3396.19,
        "rotation_period_s": 1.02595676 * 86400,
        "j2": 1.95545e-3,
        "atmosphere_height_km": 125.0,
        "soi_radius_km": 577_000,
    },
    # Jupiter
    {
        "name": "Jupiter",
        "mu_km3_s2": 126712764.1,
        "radius_km": 71492.0,
        "rotation_period_s": 9.9250 * 3600,
        "j2": 1.4736e-2,
        "atmosphere_height_km": 1000.0,         # practical above 1-bar
        "soi_radius_km": 48_200_000,
    },
    # Saturn
    {
        "name": "Saturn",
        "mu_km3_s2": 37940584.8418,
        "radius_km": 60268.0,
        "rotation_period_s": 10.656 * 3600,
        "j2": 1.6298e-2,
        "atmosphere_height_km": 1000.0,
        "soi_radius_km": 54_500_000,
    },
    # Uranus
    {
        "name": "Uranus",
        "mu_km3_s2": 5794556.4,
        "radius_km": 25559.0,
        "rotation_period_s": -17.24 * 3600,     # retrograde
        "j2": 3.34343e-3,
        "atmosphere_height_km": 500.0,
        "soi_radius_km": 51_900_000,
    },
    # Neptune
    {
        "name": "Neptune",
        "mu_km3_s2": 6836527.10058,
        "radius_km": 24764.0,
        "rotation_period_s": 16.11 * 3600,
        "j2": 3.411e-3,
        "atmosphere_height_km": 500.0,
        "soi_radius_km": 86_200_000,
    },
    # Pluto (bonus dwarf planet)
    {
        "name": "Pluto",
        "mu_km3_s2": 975.5,
        "radius_km": 1188.3,
        "rotation_period_s": -6.3872 * 86400,   # retrograde
        "j2": 0.0,
        "atmosphere_height_km": 0.0,
        "soi_radius_km": 3_000_000,             # approximate
    },
]


def seed_bodies() -> None:
    """Insert or update celestial bodies. Safe to run multiple times."""
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)

    with get_db_context() as db:
        for data in BODIES:
            existing = db.execute(
                select(CelestialBody).where(CelestialBody.name == data["name"])
            ).scalar_one_or_none()

            if existing:
                # Update in place (so constants can be refreshed)
                for key, value in data.items():
                    setattr(existing, key, value)
                print(f"  updated: {data['name']}")
            else:
                db.add(CelestialBody(**data))
                print(f"  created: {data['name']}")

        db.commit()
        print(f"\nSeeded {len(BODIES)} celestial bodies.")


if __name__ == "__main__":
    print("Seeding celestial bodies...")
    seed_bodies()
