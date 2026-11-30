from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.organizations.models import Organization


class OrganizationRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get(self, organization_id: UUID) -> Organization | None:
        return self._session.get(Organization, organization_id)

    def slug_exists(self, slug: str) -> bool:
        return (
            self._session.scalar(
                select(func.count(Organization.id)).where(Organization.slug == slug)
            )
            or 0
        ) > 0

    def add(self, organization: Organization) -> None:
        self._session.add(organization)
