import time
from collections.abc import AsyncGenerator

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.caches.body_cache import get_cache
from app.exceptions import NoConvergence, PhysicsError
from app.physics.propagation import propagate_orbit
from app.schemas.stream import (
    OrbitStateEvent,
    PropagateStreamRequest,
    StreamDone,
    StreamError,
    StreamMetadata,
)

router = APIRouter()


@router.post(
    "/propagate/stream",
    description="Stream Keplerian states at regular simulation-time intervals.",
    response_class=StreamingResponse,
)
async def propagate_orbit_stream(data: PropagateStreamRequest):
    async def event_generator() -> AsyncGenerator[str, None]:
        t_start_wall = time.perf_counter()
        try:
            body = get_cache().require_by_name(data.body)

            # compute how many events we will emit
            n_steps = int(data.duration_s / data.step_s) + 1
            if data.max_events is not None:
                n_steps = min(n_steps, data.max_events)

            meta = StreamMetadata(
                body=data.body,
                mu_km3_s2=body.mu_km3_s2,
                radius_km=body.radius_km,
                step_s=data.step_s,
                duration_s=data.duration_s,
                start_t_s=data.start_t_s,
                expected_events=n_steps,
            )
            yield f"event: metadata\ndata: {meta.model_dump_json()}\n\n"

            events_emitted = 0
            prev_t = data.start_t_s

            for i in range(n_steps):
                t = data.start_t_s + i * data.step_s
                if t > data.start_t_s + data.duration_s + 1e-9:
                    break

                result = propagate_orbit(
                    elements=data.elements_at_t0,
                    mu=body.mu_km3_s2,
                    R=body.radius_km,
                    dt_s=t,
                    tol=data.tol,
                )

                state = OrbitStateEvent(
                    t_s=t,
                    dt_from_previous_s=t - prev_t,
                    r_vec_km=result.r_vec_km,
                    v_vec_km_s=result.v_vec_km_s,
                    elements=result.new_kepler_elements
                    if data.include_elements
                    else None,
                    orbits_completed=result.orbits_completed,
                )

                yield f"event: state\ndata: {state.model_dump_json()}\n\n"
                events_emitted += 1
                prev_t = t

            done = StreamDone(
                final_t_s=prev_t,
                events_emitted=events_emitted,
                wall_time_s=time.perf_counter() - t_start_wall,
            )
            yield f"event: done\ndata: {done.model_dump_json()}\n\n"

        except (PhysicsError, NoConvergence) as exc:
            err = StreamError(message=str(exc))
            yield f"event: error\ndata: {err.model_dump_json()}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
