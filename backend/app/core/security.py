from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from typing import Any, Protocol
from uuid import uuid4

import jwt

from app.core.config import Settings
from app.core.exceptions import AuthenticationRequiredError


class Role(StrEnum):
    OWNER = "owner"
    ADMIN = "admin"
    ANALYST = "analyst"
    VIEWER = "viewer"


class Permission(StrEnum):
    WORKSPACE_READ = "workspace:read"
    WORKSPACE_MANAGE = "workspace:manage"
    MEMBER_MANAGE = "member:manage"
    SOURCE_MANAGE = "source:manage"
    INGESTION_RUN = "ingestion:run"
    SEMANTIC_EDIT = "semantic:edit"
    SEMANTIC_PUBLISH = "semantic:publish"
    ANALYTICS_QUERY = "analytics:query"
    AUDIT_READ = "audit:read"


ROLE_PERMISSIONS: dict[Role, frozenset[Permission]] = {
    Role.OWNER: frozenset(Permission),
    Role.ADMIN: frozenset(
        {
            Permission.WORKSPACE_READ,
            Permission.WORKSPACE_MANAGE,
            Permission.MEMBER_MANAGE,
            Permission.SOURCE_MANAGE,
            Permission.INGESTION_RUN,
            Permission.SEMANTIC_EDIT,
            Permission.SEMANTIC_PUBLISH,
            Permission.ANALYTICS_QUERY,
            Permission.AUDIT_READ,
        }
    ),
    Role.ANALYST: frozenset(
        {
            Permission.WORKSPACE_READ,
            Permission.INGESTION_RUN,
            Permission.SEMANTIC_EDIT,
            Permission.ANALYTICS_QUERY,
        }
    ),
    Role.VIEWER: frozenset(
        {
            Permission.WORKSPACE_READ,
            Permission.ANALYTICS_QUERY,
        }
    ),
}


def can(role: Role | str, permission: Permission) -> bool:
    try:
        resolved = Role(role)
    except ValueError:
        return False
    return permission in ROLE_PERMISSIONS[resolved]


@dataclass(frozen=True)
class Principal:
    user_id: str
    email: str | None = None
    display_name: str | None = None


class TokenVerifier(Protocol):
    def verify(self, token: str) -> Principal: ...


def create_access_token(
    principal: Principal,
    settings: Settings,
    *,
    now: datetime | None = None,
    expires_in: timedelta | None = None,
) -> str:
    issued_at = now or datetime.now(UTC)
    expires_at = issued_at + (
        expires_in if expires_in is not None else timedelta(minutes=settings.access_token_minutes)
    )
    payload: dict[str, Any] = {
        "sub": principal.user_id,
        "email": principal.email,
        "name": principal.display_name,
        "iat": int(issued_at.timestamp()),
        "exp": int(expires_at.timestamp()),
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "jti": uuid4().hex,
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


class LocalJWTVerifier:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def verify(self, token: str) -> Principal:
        try:
            payload = jwt.decode(
                token,
                self._settings.jwt_secret,
                algorithms=[self._settings.jwt_algorithm],
                audience=self._settings.jwt_audience,
                issuer=self._settings.jwt_issuer,
                options={"require": ["sub", "exp", "iat"]},
            )
        except jwt.ExpiredSignatureError as exc:
            raise AuthenticationRequiredError("The authentication token has expired.") from exc
        except jwt.InvalidTokenError as exc:
            raise AuthenticationRequiredError("The authentication token is invalid.") from exc

        subject = payload.get("sub")
        if not isinstance(subject, str) or not subject.strip():
            raise AuthenticationRequiredError("The authentication token is invalid.")

        email = payload.get("email")
        display_name = payload.get("name")
        return Principal(
            user_id=subject,
            email=email if isinstance(email, str) else None,
            display_name=display_name if isinstance(display_name, str) else None,
        )
