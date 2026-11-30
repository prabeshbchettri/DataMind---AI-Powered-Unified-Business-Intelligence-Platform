from uuid import UUID

from fastapi import APIRouter, Query, status

from app.api.dependencies import CurrentPrincipal, DbSession
from app.modules.workspaces.schemas import (
    WorkspaceCreate,
    WorkspaceListResponse,
    WorkspaceRead,
)
from app.modules.workspaces.service import WorkspaceService

router = APIRouter(prefix="/workspaces", tags=["workspaces"])


@router.get("", response_model=WorkspaceListResponse)
def list_workspaces(
    principal: CurrentPrincipal,
    session: DbSession,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> WorkspaceListResponse:
    return WorkspaceService(session).list_for_principal(principal, limit, offset)


@router.post("", response_model=WorkspaceRead, status_code=status.HTTP_201_CREATED)
def create_workspace(
    payload: WorkspaceCreate, principal: CurrentPrincipal, session: DbSession
) -> WorkspaceRead:
    return WorkspaceService(session).create(principal, payload)


@router.get("/{workspace_id}", response_model=WorkspaceRead)
def get_workspace(
    workspace_id: UUID, principal: CurrentPrincipal, session: DbSession
) -> WorkspaceRead:
    return WorkspaceService(session).get(principal, workspace_id)
