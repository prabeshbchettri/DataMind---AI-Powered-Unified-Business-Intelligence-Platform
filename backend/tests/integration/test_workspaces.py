from collections.abc import Callable
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.modules.governance.models import AuditEvent
from app.modules.workspaces.models import WorkspaceMember

pytestmark = pytest.mark.integration


def _create_workspace(
    client: TestClient, headers: dict[str, str], name: str = "Acme Analytics"
) -> dict[str, object]:
    response = client.post("/api/v1/workspaces", json={"name": name}, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def _add_member(
    session_factory: sessionmaker[Session],
    workspace: dict[str, object],
    user_id: str,
    role: str,
) -> UUID:
    with session_factory() as session:
        member = WorkspaceMember(
            workspace_id=UUID(str(workspace["id"])),
            organization_id=UUID(str(workspace["organization_id"])),
            user_id=user_id,
            email=f"{user_id}@example.com",
            display_name=user_id,
            role=role,
        )
        session.add(member)
        session.commit()
        return member.id


def test_create_list_and_get_workspace(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    created = _create_workspace(client, auth_headers)

    assert created["name"] == "Acme Analytics"
    assert created["slug"] == "acme-analytics"
    assert created["role"] == "owner"

    listed = client.get("/api/v1/workspaces", headers=auth_headers)
    assert listed.status_code == 200
    body = listed.json()
    assert body["total"] == 1
    assert body["items"][0]["id"] == created["id"]

    fetched = client.get(f"/api/v1/workspaces/{created['id']}", headers=auth_headers)
    assert fetched.status_code == 200
    assert fetched.json()["role"] == "owner"


def test_create_second_workspace_in_same_organization(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    first = _create_workspace(client, auth_headers)
    response = client.post(
        "/api/v1/workspaces",
        json={
            "name": "Acme Analytics",
            "organization_id": first["organization_id"],
        },
        headers=auth_headers,
    )

    assert response.status_code == 201
    second = response.json()
    assert second["organization_id"] == first["organization_id"]
    assert second["slug"] == "acme-analytics-2"


def test_existing_organization_requires_manage_permission(
    client: TestClient,
    auth_headers: dict[str, str],
    make_token: Callable[..., str],
    session_factory: sessionmaker[Session],
) -> None:
    workspace = _create_workspace(client, auth_headers)
    viewer_headers = {
        "Authorization": f"Bearer {make_token(user_id='viewer-1', email='v@example.com')}"
    }
    outsider_headers = {
        "Authorization": f"Bearer {make_token(user_id='outsider-1', email='o@example.com')}"
    }
    _add_member(session_factory, workspace, "viewer-1", "viewer")

    denied = client.post(
        "/api/v1/workspaces",
        json={"name": "Viewer Workspace", "organization_id": workspace["organization_id"]},
        headers=viewer_headers,
    )
    assert denied.status_code == 403
    assert denied.json()["error"]["code"] == "PERMISSION_DENIED"

    hidden = client.post(
        "/api/v1/workspaces",
        json={"name": "Outsider Workspace", "organization_id": workspace["organization_id"]},
        headers=outsider_headers,
    )
    assert hidden.status_code == 404
    assert hidden.json()["error"]["code"] == "RESOURCE_NOT_FOUND"


def test_member_role_changes_and_owner_invariants(
    client: TestClient,
    auth_headers: dict[str, str],
    make_token: Callable[..., str],
    session_factory: sessionmaker[Session],
) -> None:
    workspace = _create_workspace(client, auth_headers)
    workspace_id = UUID(str(workspace["id"]))
    viewer_member_id = _add_member(session_factory, workspace, "viewer-1", "viewer")
    admin_member_id = _add_member(session_factory, workspace, "admin-1", "admin")
    viewer_headers = {
        "Authorization": f"Bearer {make_token(user_id='viewer-1', email='v@example.com')}"
    }
    admin_headers = {
        "Authorization": f"Bearer {make_token(user_id='admin-1', email='a@example.com')}"
    }

    listed = client.get(
        f"/api/v1/members?workspace_id={workspace_id}", headers=auth_headers
    )
    assert listed.status_code == 200
    assert listed.json()["total"] == 3
    owner_member = next(
        member for member in listed.json()["items"] if member["user_id"] == "user-1"
    )

    promoted = client.patch(
        f"/api/v1/members/{viewer_member_id}/role",
        json={"role": "analyst"},
        headers=auth_headers,
    )
    assert promoted.status_code == 200
    assert promoted.json()["role"] == "analyst"

    viewer_can_read = client.get(
        f"/api/v1/workspaces/{workspace_id}", headers=viewer_headers
    )
    assert viewer_can_read.status_code == 200
    assert viewer_can_read.json()["role"] == "analyst"

    self_promotion = client.patch(
        f"/api/v1/members/{viewer_member_id}/role",
        json={"role": "owner"},
        headers=viewer_headers,
    )
    assert self_promotion.status_code == 403

    owner_demotion_by_admin = client.patch(
        f"/api/v1/members/{owner_member['id']}/role",
        json={"role": "admin"},
        headers=admin_headers,
    )
    assert owner_demotion_by_admin.status_code == 403

    admin_can_demote_analyst = client.patch(
        f"/api/v1/members/{viewer_member_id}/role",
        json={"role": "viewer"},
        headers=admin_headers,
    )
    assert admin_can_demote_analyst.status_code == 200
    assert admin_can_demote_analyst.json()["role"] == "viewer"

    last_owner_demotion = client.patch(
        f"/api/v1/members/{owner_member['id']}/role",
        json={"role": "viewer"},
        headers=auth_headers,
    )
    assert last_owner_demotion.status_code == 422
    assert last_owner_demotion.json()["error"]["code"] == "VALIDATION_ERROR"

    admin_member = client.get(
        f"/api/v1/members?workspace_id={workspace_id}", headers=auth_headers
    ).json()
    assert any(member["id"] == str(admin_member_id) for member in admin_member["items"])


def test_invalid_role_value_is_validation_error(
    client: TestClient,
    auth_headers: dict[str, str],
    make_token: Callable[..., str],
    session_factory: sessionmaker[Session],
) -> None:
    workspace = _create_workspace(client, auth_headers)
    member_id = _add_member(session_factory, workspace, "viewer-1", "viewer")
    viewer_headers = {
        "Authorization": f"Bearer {make_token(user_id='viewer-1', email='v@example.com')}"
    }

    response = client.patch(
        f"/api/v1/members/{member_id}/role",
        json={"role": "super-admin"},
        headers=viewer_headers,
    )

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_audit_events_are_recorded(
    client: TestClient,
    auth_headers: dict[str, str],
    session_factory: sessionmaker[Session],
) -> None:
    workspace = _create_workspace(client, auth_headers)
    member_id = _add_member(session_factory, workspace, "viewer-1", "viewer")

    response = client.patch(
        f"/api/v1/members/{member_id}/role",
        json={"role": "analyst"},
        headers=auth_headers,
    )
    assert response.status_code == 200

    with session_factory() as session:
        events = session.scalars(select(AuditEvent).order_by(AuditEvent.created_at)).all()

    actions = [event.action for event in events]
    assert "workspace.created" in actions
    assert "member.role_changed" in actions
    role_event = next(event for event in events if event.action == "member.role_changed")
    assert role_event.context["before"] == "viewer"
    assert role_event.context["after"] == "analyst"
