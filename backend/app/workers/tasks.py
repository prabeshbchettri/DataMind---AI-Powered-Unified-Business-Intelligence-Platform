import logging
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session, sessionmaker

from app.core.database import get_session_factory
from app.modules.ingestion.service import execute_job
from app.workers.celery_app import celery_app

logger = logging.getLogger(__name__)


def resolve_session_factory() -> sessionmaker[Session]:
    return get_session_factory()


@celery_app.task(bind=True, name="jobs.execute", max_retries=3)
def execute_job_task(self: Any, job_id: str) -> dict[str, str]:
    try:
        execute_job(UUID(job_id), resolve_session_factory())
    except Exception as exc:
        logger.exception(
            "job_task_failed",
            extra={"event": "job_task_failed", "job_id": job_id},
        )
        raise self.retry(exc=exc, countdown=min(2**self.request.retries, 30)) from exc
    return {"job_id": job_id, "status": "succeeded"}
