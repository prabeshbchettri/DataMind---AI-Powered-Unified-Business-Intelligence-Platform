import argparse
import json
import sys
from typing import Any
from uuid import UUID

from sqlalchemy import select

from app.core.config import get_settings
from app.core.database import get_session_factory
from app.core.security import Principal, create_access_token
from app.modules.ingestion.service import enqueue_debug_job, execute_job
from app.modules.workspaces.models import Workspace, WorkspaceMember
from app.modules.workspaces.schemas import WorkspaceCreate
from app.modules.workspaces.service import WorkspaceService


def _emit(payload: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(payload, indent=2, default=str) + "\n")


def _ensure_non_production() -> None:
    if get_settings().environment == "production":
        raise SystemExit("Local development tooling is disabled in production.")


def _issue_token(user_id: str, email: str | None, display_name: str | None) -> str:
    settings = get_settings()
    return create_access_token(
        Principal(user_id=user_id, email=email, display_name=display_name), settings
    )


def seed_dev(args: argparse.Namespace) -> None:
    _ensure_non_production()
    settings = get_settings()
    session_factory = get_session_factory()
    with session_factory() as session:
        existing = session.scalars(
            select(WorkspaceMember).where(WorkspaceMember.user_id == args.user_id)
        ).first()
        if existing is None:
            read = WorkspaceService(session).create(
                Principal(user_id=args.user_id, email=args.email, display_name=args.name),
                WorkspaceCreate(
                    name=args.workspace_name,
                    organization_name=args.organization_name,
                ),
            )
            workspace_id = read.id
            organization_id = read.organization_id
        else:
            workspace = session.get(Workspace, existing.workspace_id)
            if workspace is None:
                raise SystemExit("Existing membership references a missing workspace.")
            workspace_id = workspace.id
            organization_id = workspace.organization_id
    token = _issue_token(args.user_id, args.email, args.name)
    _emit(
        {
            "user_id": args.user_id,
            "organization_id": str(organization_id),
            "workspace_id": str(workspace_id),
            "environment": settings.environment,
            "access_token": token,
        }
    )


def issue_token(args: argparse.Namespace) -> None:
    _ensure_non_production()
    _emit(
        {
            "user_id": args.user_id,
            "access_token": _issue_token(args.user_id, args.email, args.name),
        }
    )


def enqueue_debug(args: argparse.Namespace) -> None:
    _ensure_non_production()
    session_factory = get_session_factory()
    workspace_id = UUID(args.workspace_id)
    with session_factory() as session:
        membership = session.scalars(
            select(WorkspaceMember).where(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == args.user_id,
            )
        ).first()
        if membership is None:
            raise SystemExit("The user is not a member of the requested workspace.")
        job = enqueue_debug_job(
            session,
            workspace_id=workspace_id,
            requested_by=args.user_id,
            payload={"source": "cli"},
        )
        job_id = job.id
    if args.execute:
        finished = execute_job(job_id, session_factory)
        _emit({"job_id": str(job_id), "status": finished.status})
        return
    _emit({"job_id": str(job_id), "status": "queued"})


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Nexus Analytics development CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    seed = subparsers.add_parser("seed-dev", help="Create a development workspace and token")
    seed.add_argument("--user-id", default="local-dev-user")
    seed.add_argument("--email", default="dev@example.com")
    seed.add_argument("--name", default="Development User")
    seed.add_argument("--workspace-name", default="Demo Workspace")
    seed.add_argument("--organization-name", default="Development Organization")
    seed.set_defaults(handler=seed_dev)

    token = subparsers.add_parser("issue-token", help="Issue a local development token")
    token.add_argument("--user-id", default="local-dev-user")
    token.add_argument("--email", default="dev@example.com")
    token.add_argument("--name", default="Development User")
    token.set_defaults(handler=issue_token)

    debug_job = subparsers.add_parser("enqueue-debug", help="Create a durable debug job")
    debug_job.add_argument("--workspace-id", required=True)
    debug_job.add_argument("--user-id", default="local-dev-user")
    debug_job.add_argument("--execute", action="store_true")
    debug_job.set_defaults(handler=enqueue_debug)

    return parser


def main() -> None:
    args = build_parser().parse_args()
    args.handler(args)


if __name__ == "__main__":
    main()
