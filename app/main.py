from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi_swagger_ui_theme import setup_swagger_ui_theme

import app.models
from app.caches.body_cache import initialize_cache
from app.config import settings
from app.db import Base, engine, get_db_context
from app.exceptions import KeplerError, kepler_exception_handler
from app.routers.bodies import router as bodies
from app.routers.frames import router as frames
from app.routers.health import router as health
from app.routers.orbits import router as orbits
from app.routers.propulsion import router as rocket
from app.routers.stream import router as orbit_stream

API_PREFIX = "/api/v1"


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.database_path.parent.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)

    with get_db_context() as db:
        initialize_cache(db)

    yield


app = FastAPI(
    title=settings.app_name,
    description=(
        "Mission-planning & orbital mechanics API.\n\n"
        "**Unit convention** (used throughout the API):\n"
        "- Distance: km\n"
        "- Time: s\n"
        "- Velocity / Δv: km/s\n"
        "- acceleration / gravity: km/s2\n"
        "- Angles: deg (API boundary), rad (internal)\n"
        "- Mass: kg\n"
        "- Thrust: N\n"
        "- Specific impulse (Isp): s\n\n"
        "Field names will specify units if deviating from this standard."
    ),
    version="0.1.0",
    lifespan=lifespan,
    docs_url=None,
)

setup_swagger_ui_theme(app, docs_path="/docs")

app.add_exception_handler(KeplerError, kepler_exception_handler)

app.include_router(health, tags=["Health Check"])
app.include_router(bodies, prefix=f"{API_PREFIX}/bodies", tags=["Celestial Bodies"])
app.include_router(orbits, prefix=f"{API_PREFIX}/calc", tags=["Orbit Basics"])
app.include_router(
    orbit_stream, prefix=f"{API_PREFIX}/calc", tags=["Orbit Prop Stream"]
)
app.include_router(
    frames, prefix=f"{API_PREFIX}/calc", tags=["Element to State Conversions"]
)
app.include_router(rocket, prefix=f"{API_PREFIX}/plan", tags=["Burn Planning"])
