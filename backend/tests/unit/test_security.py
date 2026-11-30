from datetime import UTC, datetime, timedelta

import pytest
from pydantic import ValidationError

from app.core.config import DEFAULT_DEV_JWT_SECRET, Settings
from app.core.exceptions import AuthenticationRequiredError
from app.core.security import (
    LocalJWTVerifier,
    Permission,
    Principal,
    Role,
    can,
    create_access_token,
)

pytestmark = pytest.mark.unit

SECRET = "unit-test-secret-value-with-at-least-32-chars"


def _settings(**overrides: object) -> Settings:
    values = {
        "environment": "test",
        "jwt_secret": SECRET,
        "database_url": "sqlite://",
    }
    values.update(overrides)
    return Settings(**values)


def test_access_token_round_trip() -> None:
    settings = _settings()
    principal = Principal(user_id="user-42", email="person@example.com", display_name="Person")
    token = create_access_token(principal, settings)

    assert LocalJWTVerifier(settings).verify(token) == principal


def test_expired_token_is_rejected() -> None:
    settings = _settings()
    token = create_access_token(
        Principal(user_id="user-42"),
        settings,
        now=datetime.now(UTC) - timedelta(hours=2),
        expires_in=timedelta(hours=1),
    )

    with pytest.raises(AuthenticationRequiredError):
        LocalJWTVerifier(settings).verify(token)


def test_wrong_audience_is_rejected() -> None:
    issuer_settings = _settings()
    verifier_settings = _settings(jwt_audience="a-different-audience")
    token = create_access_token(Principal(user_id="user-42"), issuer_settings)

    with pytest.raises(AuthenticationRequiredError):
        LocalJWTVerifier(verifier_settings).verify(token)


def test_tampered_token_is_rejected() -> None:
    settings = _settings()
    token = create_access_token(Principal(user_id="user-42"), settings)

    with pytest.raises(AuthenticationRequiredError):
        LocalJWTVerifier(settings).verify(f"{token[:-2]}xx")


def test_role_permission_matrix() -> None:
    assert can(Role.OWNER, Permission.MEMBER_MANAGE)
    assert can(Role.ADMIN, Permission.MEMBER_MANAGE)
    assert can(Role.ADMIN, Permission.SEMANTIC_PUBLISH)
    assert can(Role.ANALYST, Permission.SEMANTIC_EDIT)
    assert not can(Role.ANALYST, Permission.MEMBER_MANAGE)
    assert can(Role.VIEWER, Permission.WORKSPACE_READ)
    assert not can(Role.VIEWER, Permission.SOURCE_MANAGE)
    assert not can("unknown-role", Permission.WORKSPACE_READ)


def test_production_settings_reject_default_secret() -> None:
    with pytest.raises(ValidationError):
        _settings(environment="production", jwt_secret=DEFAULT_DEV_JWT_SECRET)


def test_production_settings_reject_debug() -> None:
    with pytest.raises(ValidationError):
        _settings(environment="production", debug=True)


def test_jwt_secret_minimum_length() -> None:
    with pytest.raises(ValidationError):
        _settings(jwt_secret="too-short")
