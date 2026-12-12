from fastapi import Request
from fastapi.responses import JSONResponse


class KeplerError(Exception):
    error: str = "INTERNAL_ERROR"
    status_code: int = 500

    def __init__(self, detail: dict | None = None, message: str | None = None):
        self.detail = detail or {}
        super().__init__(message or self.error)


async def kepler_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, KeplerError):
        raise exc

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.error,
            "detail": exc.detail,
        },
    )     
   
class ServiceUnavailable(KeplerError):
    error = "DB unavailable"
    status_code = 503
        
class InsufficientFuel(KeplerError):
    error = "INSUFFICIENT_FUEL"
    status_code = 422

class SpacecraftDestroyed(KeplerError):
    error = "SPACECRAFT_DESTROYED"
    status_code = 409

class NoConvergence(KeplerError):
    error = "NO_CONVERGENCE"
    status_code = 500

class BodyNotFound(KeplerError):
    error = "BODY_NOT_FOUND"
    status_code = 404



