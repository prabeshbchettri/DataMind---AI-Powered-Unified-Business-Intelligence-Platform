from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query

from app.api.dependencies import CurrentPrincipal, DbSession
from app.modules.workspaces.schemas import MemberListResponse, MemberRead, MemberRoleUpdate
from app.modules.workspaces.service import WorkspaceService

router = APIRouter(prefix="/members", tags=["members"])


@router.get("", response_model=MemberListResponse)
def list_members(
    principal: CurrentPrincipal,
    session: DbSession,
    workspace_id: Annotated[UUID, Query()],
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> MemberListResponse:
    return WorkspaceService(session).list_members(principal, workspace_id, limit, offset)


@router.patch("/{member_id}/role", response_model=MemberRead)
def change_member_role(
    member_id: UUID,
    payload: MemberRoleUpdate,
    principal: CurrentPrincipal,
    session: DbSession,
) -> MemberRead:
    return WorkspaceService(session).change_member_role(principal, member_id, payload)
