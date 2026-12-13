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


class ValueError(KeplerError):
    status_code = 422
    error = "VALUE_ERROR"


class ConflictError(KeplerError):
    status_code = 409
    error = "CONFLICT_ERROR"


class DomainError(KeplerError):
    status_code = 500
    error = "DOMAIN_ERROR"


class NotFoundError(KeplerError):
    status_code = 404
    error = "RESOURCE_NOT_FOUND"


class ServiceUnavailable(KeplerError):
    error = "DB unavailable"
    status_code = 503


class NoConvergence(DomainError):
    error = "NO_CONVERGENCE"


class PhysicsError(ValueError):
    error = "PHYSICS_ERROR"


class BodyNotFound(NotFoundError):
    error = "BODY_NOT_FOUND"
