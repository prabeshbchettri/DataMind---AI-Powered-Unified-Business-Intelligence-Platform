from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import (
    PermissionDeniedError,
    ResourceNotFoundError,
    ValidationAppError,
)
from app.core.security import Permission, Principal, Role, can
from app.modules.governance.service import record_audit
from app.modules.organizations.models import Organization
from app.modules.organizations.repository import OrganizationRepository
from app.modules.workspaces.models import Workspace, WorkspaceMember
from app.modules.workspaces.repository import MembershipRepository, WorkspaceRepository, slugify
from app.modules.workspaces.schemas import (
    MemberListResponse,
    MemberRead,
    MemberRoleUpdate,
    WorkspaceCreate,
    WorkspaceListResponse,
    WorkspaceRead,
)


def _workspace_read(workspace: Workspace, role: str) -> WorkspaceRead:
    return WorkspaceRead(
        id=workspace.id,
        organization_id=workspace.organization_id,
        name=workspace.name,
        slug=workspace.slug,
        role=Role(role),
        created_at=workspace.created_at,
    )


def _member_read(member: WorkspaceMember) -> MemberRead:
    return MemberRead(
        id=member.id,
        user_id=member.user_id,
        email=member.email,
        display_name=member.display_name,
        role=Role(member.role),
        created_at=member.created_at,
    )


class WorkspaceService:
    def __init__(self, session: Session) -> None:
        self._session = session
        self._workspaces = WorkspaceRepository(session)
        self._members = MembershipRepository(session)
        self._organizations = OrganizationRepository(session)

    def list_for_principal(
        self, principal: Principal, limit: int, offset: int
    ) -> WorkspaceListResponse:
        rows, total = self._workspaces.list_for_user(principal.user_id, limit, offset)
        return WorkspaceListResponse(
            items=[_workspace_read(workspace, role) for workspace, role in rows],
            total=total,
            limit=limit,
            offset=offset,
        )

    def create(self, principal: Principal, payload: WorkspaceCreate) -> WorkspaceRead:
        organization = self._resolve_organization(principal, payload)
        workspace = Workspace(
            organization_id=organization.id,
            name=payload.name,
            slug=self._workspaces.next_slug(organization.id, slugify(payload.name)),
        )
        self._workspaces.add(workspace)
        self._workspaces.flush()

        member = WorkspaceMember(
            workspace_id=workspace.id,
            organization_id=organization.id,
            user_id=principal.user_id,
            email=principal.email,
            display_name=principal.display_name,
            role=Role.OWNER.value,
        )
        self._members.add(member)
        record_audit(
            self._session,
            organization_id=organization.id,
            workspace_id=workspace.id,
            actor_user_id=principal.user_id,
            action="workspace.created",
            resource_type="workspace",
            resource_id=str(workspace.id),
            context={"name": workspace.name, "slug": workspace.slug},
        )
        try:
            self._session.commit()
        except IntegrityError as exc:
            self._session.rollback()
            raise ValidationAppError("A workspace with this name already exists.") from exc
        self._session.refresh(workspace)
        return _workspace_read(workspace, Role.OWNER.value)

    def get(self, principal: Principal, workspace_id: UUID) -> WorkspaceRead:
        membership = self._authorize(principal, workspace_id, Permission.WORKSPACE_READ)
        workspace = self._workspaces.get(workspace_id)
        if workspace is None:
            raise ResourceNotFoundError("Workspace was not found.")
        return _workspace_read(workspace, membership.role)

    def list_members(
        self, principal: Principal, workspace_id: UUID, limit: int, offset: int
    ) -> MemberListResponse:
        self._authorize(principal, workspace_id, Permission.WORKSPACE_READ)
        members, total = self._members.list_for_workspace(workspace_id, limit, offset)
        return MemberListResponse(
            items=[_member_read(member) for member in members],
            total=total,
            limit=limit,
            offset=offset,
        )

    def change_member_role(
        self, principal: Principal, member_id: UUID, payload: MemberRoleUpdate
    ) -> MemberRead:
        target = self._members.get(member_id)
        if target is None:
            raise ResourceNotFoundError("Member was not found.")

        actor = self._authorize(principal, target.workspace_id, Permission.MEMBER_MANAGE)
        actor_role = Role(actor.role)
        target_role = Role(target.role)

        if target_role is Role.OWNER and actor_role is not Role.OWNER:
            raise PermissionDeniedError("Only an owner can change an owner's role.")
        if payload.role is Role.OWNER and actor_role is not Role.OWNER:
            raise PermissionDeniedError("Only an owner can assign the owner role.")
        if (
            target_role is Role.OWNER
            and payload.role is not Role.OWNER
            and self._members.count_owners(target.workspace_id) == 1
        ):
            raise ValidationAppError("A workspace must retain at least one owner.")

        if target_role is payload.role:
            return _member_read(target)

        before = target.role
        target.role = payload.role.value
        record_audit(
            self._session,
            organization_id=target.organization_id,
            workspace_id=target.workspace_id,
            actor_user_id=principal.user_id,
            action="member.role_changed",
            resource_type="workspace_member",
            resource_id=str(target.id),
            context={"user_id": target.user_id, "before": before, "after": target.role},
        )
        try:
            self._session.commit()
        except IntegrityError as exc:
            self._session.rollback()
            raise ValidationAppError("The member role could not be updated.") from exc
        self._session.refresh(target)
        return _member_read(target)

    def _resolve_organization(self, principal: Principal, payload: WorkspaceCreate) -> Organization:
        if payload.organization_id is None:
            organization = Organization(
                name=payload.organization_name or f"{payload.name} Organization",
                slug=self._unique_organization_slug(payload.organization_name or payload.name),
            )
            self._organizations.add(organization)
            self._workspaces.flush()
            return organization

        existing_organization = self._organizations.get(payload.organization_id)
        roles = self._members.organization_roles(payload.organization_id, principal.user_id)
        if existing_organization is None or not roles:
            raise ResourceNotFoundError("Organization was not found.")
        if not any(can(role, Permission.WORKSPACE_MANAGE) for role in roles):
            raise PermissionDeniedError(
                "You do not have permission to create workspaces in this organization."
            )
        return existing_organization

    def _unique_organization_slug(self, name: str) -> str:
        base = slugify(name)
        candidate = base
        counter = 2
        while self._organizations.slug_exists(candidate):
            candidate = f"{base}-{counter}"[:70]
            counter += 1
        return candidate

    def _authorize(
        self, principal: Principal, workspace_id: UUID, permission: Permission
    ) -> WorkspaceMember:
        workspace = self._workspaces.get(workspace_id)
        membership = self._members.find(workspace_id, principal.user_id)
        if workspace is None or membership is None:
            raise ResourceNotFoundError("Workspace was not found.")
        if not can(membership.role, permission):
            raise PermissionDeniedError()
        return membership
