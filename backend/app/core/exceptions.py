import logging
from enum import StrEnum
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.logging import get_request_id


class ErrorCode(StrEnum):
    VALIDATION_ERROR = "VALIDATION_ERROR"
    AUTHENTICATION_REQUIRED = "AUTHENTICATION_REQUIRED"
    PERMISSION_DENIED = "PERMISSION_DENIED"
    RESOURCE_NOT_FOUND = "RESOURCE_NOT_FOUND"
    SOURCE_CONNECTION_FAILED = "SOURCE_CONNECTION_FAILED"
    SOURCE_AUTHENTICATION_FAILED = "SOURCE_AUTHENTICATION_FAILED"
    SOURCE_RATE_LIMITED = "SOURCE_RATE_LIMITED"
    SCHEMA_CHANGED = "SCHEMA_CHANGED"
    DATA_QUALITY_FAILED = "DATA_QUALITY_FAILED"
    INGESTION_FAILED = "INGESTION_FAILED"
    QUERY_REJECTED = "QUERY_REJECTED"
    QUERY_TIMEOUT = "QUERY_TIMEOUT"
    LLM_PROVIDER_UNAVAILABLE = "LLM_PROVIDER_UNAVAILABLE"
    INTERNAL_ERROR = "INTERNAL_ERROR"


class AppError(Exception):
    def __init__(
        self,
        code: ErrorCode,
        message: str,
        status_code: int,
        *,
        retryable: bool = False,
        details: list[dict[str, Any]] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.retryable = retryable
        self.details = details


class AuthenticationRequiredError(AppError):
    def __init__(self, message: str = "Authentication is required.") -> None:
        super().__init__(ErrorCode.AUTHENTICATION_REQUIRED, message, 401)


class PermissionDeniedError(AppError):
    def __init__(self, message: str = "You do not have permission to perform this action.") -> None:
        super().__init__(ErrorCode.PERMISSION_DENIED, message, 403)


class ResourceNotFoundError(AppError):
    def __init__(self, message: str = "The requested resource was not found.") -> None:
        super().__init__(ErrorCode.RESOURCE_NOT_FOUND, message, 404)


class ValidationAppError(AppError):
    def __init__(self, message: str, details: list[dict[str, Any]] | None = None) -> None:
        super().__init__(ErrorCode.VALIDATION_ERROR, message, 422, details=details)


def _error_body(
    code: str, message: str, retryable: bool, details: list[dict[str, Any]] | None
) -> dict[str, Any]:
    error: dict[str, Any] = {
        "code": code,
        "message": message,
        "request_id": get_request_id(),
        "retryable": retryable,
    }
    if details:
        error["details"] = details
    return {"error": error}


logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
        logger.warning(
            "application_error",
            extra={"event": "application_error", "status_code": exc.status_code},
        )
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_body(exc.code.value, exc.message, exc.retryable, exc.details),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        _request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        details = [
            {
                "location": ".".join(str(part) for part in error.get("loc", ())),
                "message": error.get("msg", "Invalid value."),
                "type": error.get("type", "value_error"),
            }
            for error in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content=_error_body(
                ErrorCode.VALIDATION_ERROR.value,
                "The request could not be validated.",
                False,
                details,
            ),
        )

    @app.exception_handler(StarletteHTTPException)
    async def handle_http_exception(_request: Request, exc: StarletteHTTPException) -> JSONResponse:
        if exc.status_code == 401:
            code = ErrorCode.AUTHENTICATION_REQUIRED
        elif exc.status_code == 403:
            code = ErrorCode.PERMISSION_DENIED
        elif exc.status_code == 404:
            code = ErrorCode.RESOURCE_NOT_FOUND
        else:
            code = ErrorCode.VALIDATION_ERROR
        message = (
            "The requested resource was not found."
            if exc.status_code == 404
            else "The request could not be processed."
        )
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_body(code.value, message, False, None),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_request: Request, exc: Exception) -> JSONResponse:
        logger.exception("unhandled_exception", extra={"event": "unhandled_exception"})
        return JSONResponse(
            status_code=500,
            content=_error_body(
                ErrorCode.INTERNAL_ERROR.value,
                "An internal error occurred.",
                False,
                None,
            ),
        )
