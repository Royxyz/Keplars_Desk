from typing import Any

from fastapi import Request
from fastapi.responses import JSONResponse


class KeplerError(Exception):
    code: str = "INTERNAL_ERROR"
    status_code: int = 500

    def __init__(
        self,
        detail: dict[str, Any] | None = None,
        message: str | None = None,
    ) -> None:
        self.detail = detail or {}
        super().__init__(message or self.code)


class NotFoundError(KeplerError):
    code = "RESOURCE_NOT_FOUND"
    status_code = 404


class ValidationError(KeplerError):
    code = "VALIDATION_ERROR"
    status_code = 422


class ConflictError(KeplerError):
    code = "CONFLICT"
    status_code = 409


class DomainError(KeplerError):
    code = "DOMAIN_ERROR"
    status_code = 422


class ServiceUnavailableError(KeplerError):
    code = "SERVICE_UNAVAILABLE"
    status_code = 503


class BodyNotFound(NotFoundError):
    code = "BODY_NOT_FOUND"


class SpacecraftNotFound(NotFoundError):
    code = "SPACECRAFT_NOT_FOUND"


class StationNotFound(NotFoundError):
    code = "STATION_NOT_FOUND"


class ContractNotFound(NotFoundError):
    code = "CONTRACT_NOT_FOUND"


class InsufficientFuel(DomainError):
    code = "INSUFFICIENT_FUEL"


class SpacecraftDestroyed(ConflictError):
    code = "SPACECRAFT_DESTROYED"


class NoConvergence(DomainError):
    code = "NO_CONVERGENCE"
    status_code = 500


class PhysicsError(DomainError):
    code = "PHYSICS_ERROR"


async def kepler_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, KeplerError):
        raise exc

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.code,
            "detail": exc.detail,
        },
    )
