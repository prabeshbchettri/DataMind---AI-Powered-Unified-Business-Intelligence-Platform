import re
from uuid import UUID, uuid4

from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.modules.workspaces.models import Workspace, WorkspaceMember


def slugify(value: str) -> str:
    lowered = value.strip().lower()
    collapsed = re.sub(r"[^a-z0-9]+", "-", lowered).strip("-")
    return (collapsed[:60] or "workspace").strip("-")


class WorkspaceRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, workspace_id: UUID) -> Workspace | None:
        return self._session.get(Workspace, workspace_id)

    def add(self, workspace: Workspace) -> None:
        self._session.add(workspace)

    def flush(self) -> None:
        self._session.flush()

    def slug_exists(self, organization_id: UUID, slug: str) -> bool:
        exists = self._session.scalar(
            select(Workspace.id).where(
                and_(Workspace.organization_id == organization_id, Workspace.slug == slug)
            )
        )
        return exists is not None

    def next_slug(self, organization_id: UUID, base: str) -> str:
        candidate = base
        counter = 2
        while self.slug_exists(organization_id, candidate):
            candidate = f"{base}-{counter}"[:110]
            counter += 1
            if counter > 100:
                return f"{base}-{uuid4().hex[:8]}"[:110]
        return candidate

    def list_for_user(
        self, user_id: str, limit: int, offset: int
    ) -> tuple[list[tuple[Workspace, str]], int]:
        base = (
            select(Workspace, WorkspaceMember.role)
            .join(WorkspaceMember, WorkspaceMember.workspace_id == Workspace.id)
            .where(WorkspaceMember.user_id == user_id)
            .order_by(Workspace.created_at, Workspace.id)
        )
        total = self._session.scalar(select(func.count()).select_from(base.subquery())) or 0
        rows = self._session.execute(base.limit(limit).offset(offset)).all()
        return [(row[0], row[1]) for row in rows], total


class MembershipRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, member_id: UUID) -> WorkspaceMember | None:
        return self._session.get(WorkspaceMember, member_id, with_for_update=True)

    def find(self, workspace_id: UUID, user_id: str) -> WorkspaceMember | None:
        return self._session.scalar(
            select(WorkspaceMember).where(
                and_(
                    WorkspaceMember.workspace_id == workspace_id,
                    WorkspaceMember.user_id == user_id,
                )
            )
        )

    def add(self, member: WorkspaceMember) -> None:
        self._session.add(member)

    def list_for_workspace(
        self, workspace_id: UUID, limit: int, offset: int
    ) -> tuple[list[WorkspaceMember], int]:
        base = (
            select(WorkspaceMember)
            .where(WorkspaceMember.workspace_id == workspace_id)
            .order_by(WorkspaceMember.created_at, WorkspaceMember.id)
        )
        total = self._session.scalar(select(func.count()).select_from(base.subquery())) or 0
        rows = self._session.scalars(base.limit(limit).offset(offset)).all()
        return list(rows), total

    def count_owners(self, workspace_id: UUID) -> int:
        return (
            self._session.scalar(
                select(func.count())
                .select_from(WorkspaceMember)
                .where(
                    and_(
                        WorkspaceMember.workspace_id == workspace_id,
                        WorkspaceMember.role == "owner",
                    )
                )
            )
            or 0
        )

    def organization_roles(self, organization_id: UUID, user_id: str) -> list[str]:
        rows = self._session.scalars(
            select(WorkspaceMember.role).where(
                and_(
                    WorkspaceMember.organization_id == organization_id,
                    WorkspaceMember.user_id == user_id,
                )
            )
        ).all()
        return list(set(rows))
