# Project Rules

## Engineering, Coding, Security, and Quality Standards

These rules are mandatory context for human developers and AI coding
agents working in this repository. If an instruction conflicts with a
security or data-integrity rule, the safer rule takes precedence.

## 1. General Principles

### 1.1 Build for correctness before autonomy

-   Data extraction, transformation, profiling, calculations,
    authorization, and query execution must be deterministic and
    testable.
-   AI may suggest interpretations, mappings, plans, and explanations.
-   AI output is untrusted input until validated.
-   Never use an LLM as the source of truth for a numeric business
    result.

### 1.2 Prefer simple architecture

-   Start with a modular monolith.
-   Keep API processes and background workers separate at runtime.
-   Do not introduce microservices without a demonstrated operational or
    scaling need.
-   Do not add infrastructure merely because it is fashionable.
-   Keep interfaces explicit so components can be replaced later.

### 1.3 Make important behavior observable

-   Long-running work must have durable status records.
-   Every request and background workflow should carry a correlation ID.
-   Errors must have stable machine-readable codes.
-   Dataset and semantic versions must be traceable.
-   Every analytical answer must be reproducible as far as the retained
    data and model versions permit.

### 1.4 Preserve data

-   Preserve original uploaded files and raw extracted data according to
    retention policy.
-   Never silently discard invalid records.
-   Quarantine records that cannot be processed safely.
-   Record transformations and validation outcomes.
-   Do not overwrite the last successful published dataset with a failed
    or partial run.

### 1.5 Human review for consequential meaning

-   Relationship discovery produces suggestions, not facts.
-   AI-generated column descriptions are suggestions.
-   Business metric definitions require validation and appropriate
    approval.
-   Published semantic models must be versioned.
-   Users must be able to inspect and correct suggestions.

## 2. Technology and Coding Standards

### 2.1 Python standards

-   Use a supported, pinned Python version defined by project
    configuration.
-   Use type hints for public functions and service boundaries.
-   Use Pydantic models for API and structured external contracts.
-   Use SQLAlchemy 2 style for application persistence.
-   Use Alembic for schema changes.
-   Use `pathlib` for filesystem paths.
-   Use structured logging rather than `print`.
-   Use dependency injection for external services and repositories.
-   Keep functions focused and avoid hidden global state.
-   Avoid broad `except Exception` unless the boundary logs, classifies,
    and safely re-raises or translates the error.
-   Never swallow an exception silently.

Naming: - Modules and functions: `snake_case`. - Classes:
`PascalCase`. - Constants: `UPPER_SNAKE_CASE`. - Private implementation
details: leading underscore where appropriate. - Boolean names should
read clearly, e.g. `is_active`, `has_access`.

### 2.2 TypeScript and React standards

-   Use TypeScript strict mode.
-   Avoid `any`; use `unknown` and validate data at boundaries.
-   Components use `PascalCase`.
-   Hooks use `useCamelCase`.
-   Variables and functions use `camelCase`.
-   Constants use `UPPER_SNAKE_CASE` where appropriate.
-   Keep feature-specific components inside their feature folder.
-   Keep shared UI primitives in `components/ui`.
-   Keep API calls in typed service modules, not scattered through
    components.
-   Use TanStack Query or the chosen server-state library for remote
    state.
-   Do not duplicate server state in multiple local stores without a
    clear reason.
-   Use accessible semantic HTML.
-   Forms must show field-level validation and submission state.

### 2.3 API standards

-   Use `/api/v1` versioned routes.
-   Use plural resource names.
-   Use Pydantic request and response schemas.
-   Return consistent error structures.
-   Use `201 Created` for successful resource creation.
-   Use `202 Accepted` for asynchronous jobs.
-   Use `204 No Content` where appropriate.
-   Paginate potentially large collections.
-   Use idempotency keys for retryable creation or execution requests.
-   Do not expose internal database models directly as API contracts.
-   Do not expose secrets, stack traces, internal file paths, or raw
    provider errors.

### 2.4 Database standards

-   Every schema change must use a migration.
-   Never edit an already-applied production migration to change
    history.
-   Add foreign keys and uniqueness constraints where they protect
    invariants.
-   Index tenant/workspace ownership fields and actual query access
    paths.
-   Use transactions for multi-record state transitions.
-   Use optimistic locking or version checks for concurrently edited
    semantic models.
-   Store timestamps in UTC.
-   Use explicit decimal/numeric types for monetary calculations; do not
    use binary floating point for authoritative financial totals.
-   Use JSONB only for genuinely flexible metadata, not as a substitute
    for relational modeling.
-   Do not store large raw datasets or query-result payloads in metadata
    tables.

### 2.5 Formatting and quality tools

Recommended: - Python: Ruff for linting/formatting, mypy or Pyright
where useful, pytest. - Frontend: ESLint, Prettier, TypeScript compiler,
Vitest, Playwright. - API contracts: OpenAPI generation and contract
tests. - Dependency security: automated vulnerability scanning. - Git:
small, descriptive commits and reviewed pull requests.

Formatting and lint rules must be configured in repository files rather
than relying on individual developer preference.

## 3. Error Handling Strategy

### 3.1 Error categories

Use explicit categories: - `VALIDATION_ERROR` -
`AUTHENTICATION_REQUIRED` - `PERMISSION_DENIED` - `RESOURCE_NOT_FOUND` -
`SOURCE_CONNECTION_FAILED` - `SOURCE_AUTHENTICATION_FAILED` -
`SOURCE_RATE_LIMITED` - `SCHEMA_CHANGED` - `DATA_QUALITY_FAILED` -
`INGESTION_FAILED` - `QUERY_REJECTED` - `QUERY_TIMEOUT` -
`LLM_PROVIDER_UNAVAILABLE` - `INTERNAL_ERROR`

### 3.2 Backend behavior

-   Catch errors at boundaries where they can be translated into domain
    errors.
-   Preserve the original exception as the cause.
-   Log stack traces internally with correlation IDs.
-   Return safe messages to users.
-   Distinguish permanent failures from transient failures.
-   Retry only operations classified as retryable.
-   Use bounded exponential backoff with jitter.
-   Do not retry invalid credentials indefinitely.
-   Ensure task retries are idempotent.
-   Persist final failure state and useful diagnostics.

### 3.3 Frontend behavior

Every asynchronous screen must support: - Loading state. - Empty
state. - Success state. - Recoverable error state. - Permission-denied
state. - Stale-data state where applicable.

User messages should explain: - What failed. - Whether data was
changed. - Whether retry is safe. - What action the user can take.

Do not show raw SQL errors, Python tracebacks, provider payloads, or
secrets.

### 3.4 Background job behavior

-   Job state is stored durably in PostgreSQL.
-   Queue delivery is treated as at-least-once.
-   Workers must tolerate duplicate delivery.
-   Retry count and next retry time are recorded.
-   Checkpoints advance only after the corresponding data is safely
    persisted and publication rules are satisfied.
-   Cancellation must be cooperative and leave consistent state.
-   A failed run must not make a partial dataset appear current.

## 4. Security Constraints

### 4.1 Never do the following

-   Never commit API keys, passwords, tokens, private keys, or
    production connection strings.
-   Never store plaintext source credentials in PostgreSQL.
-   Never log secrets or complete sensitive connection configurations.
-   Never allow an LLM to receive database credentials.
-   Never let the LLM execute arbitrary Python, shell commands, or
    unrestricted SQL.
-   Never trust tenant IDs supplied by the browser without authorization
    checks.
-   Never use frontend-only role checks as security.
-   Never allow a query to access another tenant's dataset.
-   Never execute generated SQL before parsing and policy validation.
-   Never enable write access to customer source databases for analytics
    by default.
-   Never send full source tables to an LLM when a schema summary or
    aggregate is sufficient.
-   Never expose internal storage paths or signed URLs without
    authorization and expiry.
-   Never disable TLS verification to make a connector work.
-   Never silently bypass failed validation.

### 4.2 Always do the following

-   Authenticate every protected request.
-   Resolve organization and workspace membership server-side.
-   Check resource ownership and action permission on every operation.
-   Use least-privilege database credentials.
-   Use read-only source accounts for analytics.
-   Encrypt data in transit and at rest.
-   Store secret references rather than secret values in application
    records.
-   Validate uploaded files, file size, MIME/type, and parsing limits.
-   Protect against path traversal and malicious file content.
-   Apply query timeout, memory, row-count, and concurrency limits.
-   Mask or exclude sensitive columns from AI context.
-   Audit sensitive administrative and data-access operations.
-   Use private object-storage buckets and scoped access.
-   Keep dependencies patched and scan them.
-   Test cross-tenant access denial.

### 4.3 SQL safety

-   Parse SQL into an AST.
-   Allow only supported read-only statement types.
-   Reject multiple statements unless explicitly supported and safely
    separated.
-   Reject DDL and DML.
-   Resolve tables and columns against the authorized semantic catalog.
-   Enforce tenant and dataset permissions independently of SQL text.
-   Use parameter binding for values.
-   Do not rely on string matching alone.
-   Execute under restricted credentials and resource limits.
-   Treat query cost estimation as advisory, not a security boundary.

### 4.4 LLM safety

-   Treat user prompts, uploaded text, source metadata, and retrieved
    documents as untrusted.
-   Keep system instructions separate from retrieved content.
-   Expose narrow, typed tools.
-   Validate structured model output.
-   Apply tool allowlists and bounded call counts.
-   Require user confirmation for future write-capable actions.
-   Ground explanations in executed results.
-   Do not claim a query ran if execution did not succeed.
-   Do not invent missing values or silently fill absent data.

## 5. Performance Constraints

-   Do not run heavy data processing inside HTTP request handlers.
-   Use workers for ingestion, profiling, transformations, and long
    queries.
-   Stream or batch large source extracts.
-   Avoid loading entire large datasets into memory.
-   Prefer columnar processing and Parquet for analytical workloads.
-   Use pagination for previews and query results.
-   Set configurable maximum file size, rows, execution duration, and
    result size.
-   Apply database connection pooling and bounded worker concurrency.
-   Cache only results whose tenant, permissions, dataset versions, and
    semantic model versions are part of the cache key.
-   Invalidate or version caches when relevant data or definitions
    change.
-   Avoid repeated LLM calls for deterministic operations.
-   Use smaller models for simple classification when evaluation
    supports them.
-   Record token usage and provider latency.
-   Benchmark before adding distributed infrastructure.

## 6. Project Structure Constraints

-   Frontend features live under `frontend/features`.
-   Shared visual primitives live under `frontend/components/ui`.
-   API route handlers remain thin.
-   Domain rules live in backend modules.
-   Persistence logic belongs in repositories or clearly defined
    persistence adapters.
-   Connector-specific logic lives under `connectors/<provider>`.
-   Shared connector contracts live in `connectors/base.py`.
-   Background task entry points live in worker/task modules.
-   Data transformations must not be hidden in API endpoints.
-   AI prompts and structured schemas must be versioned and testable.
-   Database migrations live in the migration directory.
-   Architecture decisions belong in `docs/decisions`.
-   Tests mirror the modules they validate.
-   Do not create a generic `utils.py` containing unrelated business
    logic.
-   Do not create circular module imports.
-   Do not let one module reach into another module's private repository
    implementation.

## 7. Do's and Don'ts

### Do

-   Read the relevant module and its tests before changing it.
-   Explain the intended behavior before making a large architectural
    change.
-   Use typed interfaces and explicit contracts.
-   Add tests for bug fixes.
-   Add migrations for database changes.
-   Preserve backward compatibility where possible.
-   Use deterministic code for calculations.
-   Record provenance and lineage.
-   Add observability to background workflows.
-   Handle retries and duplicate delivery.
-   Validate data before publication.
-   Ask for clarification when business definitions are ambiguous.
-   Update documentation when behavior or contracts change.
-   Keep changes small and reviewable.

### Don't

-   Don't rewrite working modules without a demonstrated reason.
-   Don't introduce microservices prematurely.
-   Don't add a vector database without a concrete retrieval need.
-   Don't add a new dependency for a trivial function.
-   Don't treat an LLM suggestion as approved business truth.
-   Don't execute model-generated SQL without independent validation.
-   Don't silently discard malformed records.
-   Don't use floats for authoritative monetary calculations.
-   Don't mix tenant data.
-   Don't use production credentials in development.
-   Don't commit generated datasets, secrets, caches, or local database
    files.
-   Don't mark a task complete because the UI looks correct; verify
    behavior and tests.

## 8. AI Coding Agent Workflow Rules

When an AI coding agent works in this repository:

1.  Inspect the repository structure and existing conventions first.
2.  Read the relevant PRD, Architecture, Rules, Design, Task, and Memory
    context.
3.  Identify the exact module and data flow affected.
4.  State assumptions when requirements are unclear.
5.  Propose a small implementation plan for non-trivial work.
6.  Preserve existing behavior unless a change is requested.
7.  Implement one coherent unit at a time.
8.  Add or update tests.
9.  Run relevant lint, type, unit, and integration checks.
10. Report exactly what changed and which checks passed or failed.
11. Do not claim tests passed if they were not run.
12. Update `Memory.md` only with verified project progress and
    decisions.
13. Do not silently change architecture decisions; document the
    trade-off and request approval when material.
