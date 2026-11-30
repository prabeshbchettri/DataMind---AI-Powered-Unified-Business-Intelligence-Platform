from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.core.exceptions import ResourceNotFoundError
from app.modules.ingestion.models import JobRecord, JobStatus
from app.modules.ingestion.service import enqueue_debug_job, execute_job

pytestmark = pytest.mark.integration


def _workspace_id(client: TestClient, headers: dict[str, str]) -> UUID:
    response = client.post(
        "/api/v1/workspaces", json={"name": "Job Test Workspace"}, headers=headers
    )
    assert response.status_code == 201, response.text
    return UUID(response.json()["id"])


def test_job_execution_is_durable_and_idempotent(
    client: TestClient,
    auth_headers: dict[str, str],
    session_factory: sessionmaker[Session],
) -> None:
    workspace_id = _workspace_id(client, auth_headers)
    with session_factory() as session:
        job = enqueue_debug_job(
            session, workspace_id=workspace_id, requested_by="user-1"
        )
        job_id = job.id
        assert job.status == JobStatus.QUEUED.value

    finished = execute_job(job_id, session_factory)
    assert finished.status == JobStatus.SUCCEEDED.value
    assert finished.attempts == 1
    assert finished.result is not None
    assert finished.result["task_name"] == "debug.noop"

    repeated = execute_job(job_id, session_factory)
    assert repeated.attempts == 1
    assert repeated.status == JobStatus.SUCCEEDED.value

    with session_factory() as session:
        stored = session.get(JobRecord, job_id)
        assert stored is not None
        assert stored.status == JobStatus.SUCCEEDED.value
        assert stored.attempts == 1


def test_execute_missing_job_raises_domain_error(
    session_factory: sessionmaker[Session],
) -> None:
    with pytest.raises(ResourceNotFoundError):
        execute_job(uuid4(), session_factory)


def test_celery_worker_task_runs_job(
    client: TestClient,
    auth_headers: dict[str, str],
    session_factory: sessionmaker[Session],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    workspace_id = _workspace_id(client, auth_headers)
    with session_factory() as session:
        job = enqueue_debug_job(
            session, workspace_id=workspace_id, requested_by="user-1"
        )
        job_id = job.id

    from app.workers import tasks as worker_tasks
    from app.workers.celery_app import celery_app

    monkeypatch.setattr(worker_tasks, "resolve_session_factory", lambda: session_factory)
    previous_eager = celery_app.conf.task_always_eager
    previous_propagates = celery_app.conf.task_eager_propagates
    celery_app.conf.task_always_eager = True
    celery_app.conf.task_eager_propagates = True
    try:
        result = worker_tasks.execute_job_task.apply(args=[str(job_id)])
    finally:
        celery_app.conf.task_always_eager = previous_eager
        celery_app.conf.task_eager_propagates = previous_propagates

    assert result.successful()
    assert result.result == {"job_id": str(job_id), "status": "succeeded"}
    with session_factory() as session:
        stored = session.get(JobRecord, job_id)
        assert stored is not None
        assert stored.status == JobStatus.SUCCEEDED.value
