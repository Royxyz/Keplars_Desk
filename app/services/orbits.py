from sqlalchemy import select
from sqlalchemy.orm import Session

from app.exceptions import BodyNotFound
from app.models import CelestialBody
from app.physics.kepler import Orbit
from app.schemas.orbits import OrbitRequest


def get_orbit_properties(db: Session, data: OrbitRequest, output: int):
    body = db.scalar(
        select(CelestialBody).where(CelestialBody.name.ilike(f"%{data.body_name}%"))
    )
    
    if body is None:
        raise BodyNotFound()
    
    orbit = Orbit(body.radius_km, body.mu_km3_s2, data.a_km, data.ecc)
    
    if output == 1:
        return {"orbital_speed" : orbit.get_orbital_speed(data.radius)}
    if output == 2:
        return {"escape speed" : orbit.get_escape_speed(data.radius)}
    if output == 0:
        return orbit


    