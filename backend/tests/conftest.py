from collections.abc import Callable, Iterator
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_db
from app.core.config import Settings
from app.core.database import Base
from app.core.security import Principal, create_access_token
from app.main import create_app
from app.modules.connections import models as connections_models
from app.modules.governance import models as governance_models
from app.modules.ingestion import models as ingestion_models
from app.modules.organizations import models as organizations_models
from app.modules.workspaces import models as workspaces_models

_MODEL_MODULES = (
    connections_models,
    governance_models,
    ingestion_models,
    organizations_models,
    workspaces_models,
)

TEST_JWT_SECRET = "test-only-secret-value-with-at-least-32-chars"


@pytest.fixture()
def settings() -> Settings:
    return Settings(
        environment="test",
        debug=False,
        jwt_secret=TEST_JWT_SECRET,
        database_url="sqlite://",
        cors_origins="http://localhost:3000",
    )


@pytest.fixture()
def session_factory() -> Iterator[sessionmaker[Session]]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    yield factory
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture()
def client(
    settings: Settings, session_factory: sessionmaker[Session]
) -> Iterator[TestClient]:
    app = create_app(settings)

    def override_get_db() -> Iterator[Session]:
        with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def make_token(settings: Settings) -> Callable[..., str]:
    def _make(
        user_id: str = "user-1",
        email: str | None = "user1@example.com",
        display_name: str | None = "User One",
    ) -> str:
        return create_access_token(
            Principal(user_id=user_id, email=email, display_name=display_name), settings
        )

    return _make


@pytest.fixture()
def auth_headers(make_token: Callable[..., str]) -> dict[str, str]:
    return {"Authorization": f"Bearer {make_token()}"}


def workspace_payload(name: str = "Acme Analytics") -> dict[str, str]:
    return {"name": name}


def unique_user(prefix: str = "user") -> str:
    return f"{prefix}-{uuid4().hex[:10]}"
