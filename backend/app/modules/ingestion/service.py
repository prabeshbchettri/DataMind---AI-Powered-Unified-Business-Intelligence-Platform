import logging
from datetime import timedelta
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session, sessionmaker

from app.core.database import utcnow
from app.core.exceptions import ResourceNotFoundError
from app.modules.ingestion.models import JobRecord, JobStatus

logger = logging.getLogger(__name__)

_TERMINAL_STATUSES = {JobStatus.SUCCEEDED.value, JobStatus.CANCELLED.value}


def enqueue_debug_job(
    session: Session,
    *,
    workspace_id: UUID | None,
    requested_by: str,
    payload: dict[str, Any] | None = None,
) -> JobRecord:
    job = JobRecord(
        workspace_id=workspace_id,
        task_name="debug.noop",
        status=JobStatus.QUEUED.value,
        requested_by=requested_by,
        payload=payload or {},
    )
    session.add(job)
    session.commit()
    session.refresh(job)
    return job


def execute_job(job_id: UUID, session_factory: sessionmaker[Session]) -> JobRecord:
    with session_factory() as session:
        job = session.get(JobRecord, job_id, with_for_update=True)
        if job is None:
            raise ResourceNotFoundError("Job was not found.")
        if job.status in _TERMINAL_STATUSES:
            return job
        if job.attempts >= job.max_attempts:
            job.status = JobStatus.FAILED.value
            job.finished_at = utcnow()
            job.error_message = "Maximum attempts exhausted."
            session.commit()
            return job

        job.status = JobStatus.RUNNING.value
        job.attempts += 1
        job.started_at = job.started_at or utcnow()
        session.commit()
        logger.info("job_started", extra={"event": "job_started", "job_id": str(job.id)})

        try:
            job.result = {
                "task_name": job.task_name,
                "attempt": job.attempts,
                "completed_at": utcnow().isoformat(),
            }
            job.status = JobStatus.SUCCEEDED.value
            job.finished_at = utcnow()
            job.next_retry_at = None
            job.error_message = None
            session.commit()
        except Exception as exc:
            session.rollback()
            job = session.get(JobRecord, job_id, with_for_update=True)
            if job is None:
                raise ResourceNotFoundError("Job was not found.") from exc
            job.status = JobStatus.FAILED.value
            job.error_message = "The job could not be completed."
            job.next_retry_at = utcnow() + timedelta(seconds=min(2**job.attempts, 60))
            session.commit()
            logger.exception("job_failed", extra={"event": "job_failed", "job_id": str(job_id)})
            raise

        logger.info("job_succeeded", extra={"event": "job_succeeded", "job_id": str(job.id)})
        return job
