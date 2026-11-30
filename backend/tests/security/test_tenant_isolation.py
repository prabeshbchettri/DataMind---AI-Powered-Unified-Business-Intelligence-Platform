from collections.abc import Callable
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.modules.workspaces.models import WorkspaceMember

pytestmark = pytest.mark.security


def _create_workspace(client: TestClient, headers: dict[str, str]) -> dict[str, object]:
    response = client.post(
        "/api/v1/workspaces",
        json={"name": "Tenant A Workspace"},
        headers=headers,
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_cross_tenant_access_is_denied(
    client: TestClient,
    auth_headers: dict[str, str],
    make_token: Callable[..., str],
    session_factory: sessionmaker[Session],
) -> None:
    workspace = _create_workspace(client, auth_headers)
    workspace_id = workspace["id"]
    owner_headers = auth_headers
    other_headers = {
        "Authorization": f"Bearer {make_token(user_id='tenant-b-user', email='b@example.com')}"
    }

    members = client.get(
        f"/api/v1/members?workspace_id={workspace_id}", headers=owner_headers
    )
    assert members.status_code == 200
    owner_member_id = members.json()["items"][0]["id"]

    workspace_read = client.get(
        f"/api/v1/workspaces/{workspace_id}", headers=other_headers
    )
    assert workspace_read.status_code == 404
    assert workspace_read.json()["error"]["code"] == "RESOURCE_NOT_FOUND"

    member_read = client.get(
        f"/api/v1/members?workspace_id={workspace_id}", headers=other_headers
    )
    assert member_read.status_code == 404

    role_change = client.patch(
        f"/api/v1/members/{owner_member_id}/role",
        json={"role": "viewer"},
        headers=other_headers,
    )
    assert role_change.status_code == 404

    organization_escape = client.post(
        "/api/v1/workspaces",
        json={"name": "Tenant B Workspace", "organization_id": workspace["organization_id"]},
        headers=other_headers,
    )
    assert organization_escape.status_code == 404

    other_list = client.get("/api/v1/workspaces", headers=other_headers)
    assert other_list.status_code == 200
    assert other_list.json()["total"] == 0

    with session_factory() as session:
        memberships = session.scalars(
            select(WorkspaceMember).where(WorkspaceMember.user_id == "tenant-b-user")
        ).all()
        assert memberships == []


def test_guessed_workspace_uuid_does_not_leak_existence(
    client: TestClient,
    auth_headers: dict[str, str],
    make_token: Callable[..., str],
) -> None:
    _create_workspace(client, auth_headers)
    other_headers = {
        "Authorization": f"Bearer {make_token(user_id='guessing-user', email='g@example.com')}"
    }
    missing_id = UUID("00000000-0000-0000-0000-000000000000")

    missing = client.get(f"/api/v1/workspaces/{missing_id}", headers=other_headers)
    assert missing.status_code == 404