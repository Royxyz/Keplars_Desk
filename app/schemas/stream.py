# schemas/stream.py
from typing import Literal

from pydantic import BaseModel, Field, FiniteFloat

from app.schemas.frames import DerivedOrbit, KeplerElements, KeplerElementsInput, Vec3


class PropagateStreamRequest(BaseModel):
    """Configuration for a streaming Keplerian propagation."""

    body: str = Field(min_length=1, description="Central body name (case-insensitive)")
    elements_at_t0: KeplerElementsInput

    step_s: float = Field(
        gt=0,
        allow_inf_nan=False,
        description="Simulation time between emitted states [s]",
    )
    duration_s: float = Field(
        gt=0,
        allow_inf_nan=False,
        description="Total simulation time to cover [s]",
    )
    max_events: int | None = Field(
        default=None,
        gt=0,
        description="Optional hard cap on number of state events",
    )
    start_t_s: float = Field(
        default=0.0,
        description="Absolute simulation time of the first emitted state",
    )
    include_elements: bool = Field(
        default=True,
        description="Include Kepler elements in each state event",
    )
    include_derived: bool = Field(
        default=False,
        description="Include derived orbit quantities in each state event",
    )
    tol: float = Field(
        default=1e-10,
        gt=0,
        allow_inf_nan=False,
        description="Propagation tolerance",
    )


class StreamMetadata(BaseModel):
    event: Literal["metadata"] = "metadata"
    body: str
    mu_km3_s2: float
    radius_km: float
    step_s: float
    duration_s: float
    start_t_s: float
    expected_events: int


class OrbitStateEvent(BaseModel):
    event: Literal["state"] = "state"
    t_s: float
    dt_from_previous_s: float
    r_vec_km: Vec3
    v_vec_km_s: Vec3
    elements: KeplerElements | None = None
    derived: DerivedOrbit | None = None
    orbits_completed: int = 0
    radius_km: FiniteFloat | None = None
    speed_km_s: FiniteFloat | None = None
    altitude_km: FiniteFloat | None = None


class StreamDone(BaseModel):
    event: Literal["done"] = "done"
    final_t_s: float
    events_emitted: int
    wall_time_s: float | None = None


class StreamError(BaseModel):
    event: Literal["error"] = "error"
    message: str
    t_s: float | None = None
