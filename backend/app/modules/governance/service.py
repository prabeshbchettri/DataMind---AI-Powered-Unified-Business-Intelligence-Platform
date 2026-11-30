from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.governance.models import AuditEvent


def record_audit(
    session: Session,
    *,
    organization_id: UUID,
    workspace_id: UUID | None,
    actor_user_id: str | None,
    action: str,
    resource_type: str,
    resource_id: str,
    context: dict[str, Any] | None = None,
) -> None:
    session.add(
        AuditEvent(
            organization_id=organization_id,
            workspace_id=workspace_id,
            actor_user_id=actor_user_id,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            context=context or {},
        )
    )
