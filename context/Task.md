# Development Plan and Task Breakdown

## Nexus Analytics --- Multi-Source AI Analytics Platform

**Planning status:** Proposed implementation backlog\
**Priority:** Correctness and end-to-end value before advanced autonomy\
**Estimation:** Low / Medium / High indicates relative implementation
complexity, not a time commitment.

## 1. Full Development Plan

## Phase 1: Project Setup and Foundation

### P1-01 --- Confirm product scope and architecture

**What it involves** - Confirm MVP source types and limits. - Confirm
tenant/workspace model. - Confirm control-plane versus data-plane
boundaries. - Confirm read-only analytics policy. - Record architecture
decisions.

**Acceptance criteria** - PRD and Architecture documents agree. - MVP
and out-of-scope features are explicit. - Open decisions have owners. -
Architecture decisions are recorded.

**Complexity:** Medium\
**Dependencies:** None

### P1-02 --- Initialize repository and development tooling

**What it involves** - Create repository structure. - Configure Python
project and frontend package manager. - Add linting, formatting, type
checking, and test configuration. - Add `.gitignore`, `.env.example`,
and README.

**Acceptance criteria** - Backend and frontend install cleanly. - Lint
and type-check commands run. - Test commands run. - No secrets or
generated artifacts are committed.

**Complexity:** Low\
**Dependencies:** P1-01

### P1-03 --- Configure local infrastructure

**What it involves** - Docker Compose for PostgreSQL, Redis, and
MinIO. - Configure local environment variables. - Add health checks and
persistent development volumes. - Document startup and shutdown
commands.

**Acceptance criteria** - All infrastructure containers start
successfully. - Health checks pass. - Backend can connect to PostgreSQL
and Redis. - Backend can write and read a local object-storage artifact.

**Complexity:** Medium\
**Dependencies:** P1-02

### P1-04 --- Build FastAPI application foundation

**What it involves** - Application entry point. - Configuration
management. - Database session management. - API version router. -
Request ID middleware. - Standard error response. - Health endpoints.

**Acceptance criteria** - Application starts locally. - `/health/live`
and `/health/ready` behave correctly. - API errors follow a consistent
schema. - Configuration is environment-driven.

**Complexity:** Medium\
**Dependencies:** P1-03

### P1-05 --- Build Next.js frontend foundation

**What it involves** - Initialize Next.js and TypeScript. - Configure
Tailwind and shared UI primitives. - Create application layout and
navigation. - Create typed API client. - Add loading, error, and
empty-state primitives.

**Acceptance criteria** - Frontend starts locally. - Navigation works. -
API client can call backend health endpoint. - Design tokens and
component conventions are documented.

**Complexity:** Medium\
**Dependencies:** P1-02

### P1-06 --- Implement database models and migrations

**What it involves** - Organization and workspace models. - Membership
and role models. - Data source and secret-reference metadata. - Job and
event records. - Initial Alembic migration.

**Acceptance criteria** - Migrations apply to a clean database. -
Foreign keys and unique constraints are present. - Tests cover key
ownership constraints. - No plaintext credentials are stored.

**Complexity:** High\
**Dependencies:** P1-03, P1-04

### P1-07 --- Implement authentication and tenant authorization

**What it involves** - Integrate selected authentication provider. -
Validate identity on backend requests. - Resolve organization/workspace
context. - Implement role and permission checks. - Add cross-tenant
denial tests.

**Acceptance criteria** - Unauthenticated requests are rejected. -
Authorized users can access their workspace. - Users cannot access
another tenant's resources by changing IDs. - Permission checks are
enforced by backend services.

**Complexity:** High\
**Dependencies:** P1-06

### P1-08 --- Configure background job infrastructure

**What it involves** - Configure Celery and Redis. - Create worker
process. - Create durable job records. - Add task correlation IDs. - Add
retry policy and task idempotency conventions.

**Acceptance criteria** - A test task can be queued and executed. - Job
state persists in PostgreSQL. - Worker restart behavior is tested. -
Duplicate delivery does not duplicate the logical result.

**Complexity:** Medium\
**Dependencies:** P1-03, P1-06

**Phase 1 milestone M1 --- Foundation ready**

The application runs locally, users are authenticated, workspace
isolation works, and API/worker infrastructure is operational.

## Phase 2: Core Features Development

### P2-01 --- Define connector protocol and registry

**What it involves** - Define connection, test, discovery, extraction,
capabilities, and cleanup methods. - Create connector registry. - Define
connector error categories. - Add contract tests.

**Acceptance criteria** - A fake connector passes the contract suite. -
Unsupported capabilities are explicit. - Connector errors are
normalized. - Connector code is isolated from API route handlers.

**Complexity:** High\
**Dependencies:** P1-04, P1-08

### P2-02 --- Implement PostgreSQL connector

**What it involves** - Secure connection handling. - Connection
testing. - Schema/table/view discovery. - Column and type discovery. -
Full extraction. - Initial incremental strategy where reliable.

**Acceptance criteria** - Connector discovers authorized assets. -
Extracts a reference dataset. - Handles invalid credentials and network
errors. - Does not log credentials. - Contract tests pass.

**Complexity:** High\
**Dependencies:** P2-01

### P2-03 --- Implement CSV and Excel ingestion

**What it involves** - Secure upload endpoint. - File type and size
validation. - CSV encoding/delimiter/header handling. - Excel worksheet
discovery. - Data type inference. - Raw file preservation. - Parsing
error reporting.

**Acceptance criteria** - Supported CSV and Excel fixtures ingest
successfully. - Multiple worksheets can be selected. - Invalid and
oversized files are rejected safely. - Original file is preserved
according to retention rules. - Parsing diagnostics are visible.

**Complexity:** Medium\
**Dependencies:** P1-03, P1-08

### P2-04 --- Implement MySQL connector

**What it involves** - Connection testing. - Schema and table
discovery. - Full extraction. - Capability reporting. - Safe handling of
type differences.

**Acceptance criteria** - MySQL connector passes contract tests. -
Reference datasets are extracted correctly. - Credentials and connection
errors are handled safely.

**Complexity:** High\
**Dependencies:** P2-01

### P2-05 --- Implement MongoDB connector

**What it involves** - Connection testing. - Database and collection
discovery. - Document extraction. - Nested document and array
handling. - Schema sampling and drift detection.

**Acceptance criteria** - Nested documents are preserved or normalized
according to documented rules. - Arrays are not silently flattened into
ambiguous data. - Dynamic schema changes are recorded. - Contract tests
pass.

**Complexity:** High\
**Dependencies:** P2-01

### P2-06 --- Build source connection management

**What it involves** - Create/edit/test/disable source APIs. - Store
secret references. - Display connection status. - Select source
assets. - Validate tenant ownership.

**Acceptance criteria** - User can create and test a source. - Secrets
are stored externally. - Source assets are discoverable. - Unauthorized
users cannot inspect source details.

**Complexity:** High\
**Dependencies:** P1-07, P2-01

### P2-07 --- Build ingestion job orchestration

**What it involves** - Create sync runs. - Dispatch jobs. - Track state
transitions. - Retry transient errors. - Persist checkpoints. - Support
cancellation where safe. - Add outbox event publishing.

**Acceptance criteria** - Job status is durable. - Duplicate task
delivery is safe. - Failed credentials do not retry indefinitely. -
Checkpoints do not advance after failed publication. - User can inspect
logs and status.

**Complexity:** High\
**Dependencies:** P1-08, P2-02, P2-03

### P2-08 --- Build raw and analytical storage adapters

**What it involves** - Object-storage abstraction. - Tenant-aware
storage paths. - Raw artifact manifests. - Parquet read/write. - Dataset
version records. - Local MinIO and production S3 compatibility.

**Acceptance criteria** - Raw artifacts can be written and retrieved. -
Parquet files can be read by DuckDB. - Manifests record schema and
version. - Storage access is tenant-scoped.

**Complexity:** High\
**Dependencies:** P1-03, P1-06

### P2-09 --- Build data preparation pipeline

**What it involves** - Normalize extracted records. - Convert types. -
Preserve source metadata. - Handle nulls and malformed values. -
Deduplicate using documented keys/rules. - Quarantine invalid records. -
Publish validated versions atomically.

**Acceptance criteria** - Reference datasets produce deterministic
output. - Invalid records have explicit reasons. - Failed runs do not
replace the last good published version. - Reprocessing is idempotent.

**Complexity:** High\
**Dependencies:** P2-07, P2-08

### P2-10 --- Build metadata catalog and profiling

**What it involves** - Register datasets, schemas, columns, and
versions. - Calculate row counts, null rates, distinct counts,
distributions, and type information. - Store profile runs. - Detect
schema changes.

**Acceptance criteria** - Profiles are reproducible. - Profile results
reference exact dataset versions. - Schema changes create versioned
records. - Large datasets are profiled using bounded or sampled
strategies where necessary.

**Complexity:** High\
**Dependencies:** P2-09

### P2-11 --- Build relationship discovery

**What it involves** - Candidate key detection. - Type compatibility. -
Value overlap and referential coverage. - Cardinality estimates. -
Candidate relationship storage. - Review and approval APIs.

**Acceptance criteria** - Suggestions include evidence. - Confidence is
not represented without a defined scoring method. - Users can
approve/reject suggestions. - Approved relationships are versioned and
auditable. - Similar column names alone do not create approved joins.

**Complexity:** High\
**Dependencies:** P2-10

### P2-12 --- Build semantic model engine

**What it involves** - Business entities. - Metrics and dimensions. -
Formula definitions. - Filters, grain, units, and relationships. - Draft
validation. - Versioning and publishing.

**Acceptance criteria** - Invalid references are rejected. - Metric
formulas can be inspected. - Published versions are immutable. - Query
services can resolve an approved version. - Material changes require
appropriate review.

**Complexity:** High\
**Dependencies:** P2-11

**Phase 2 milestone M2 --- Unified data foundation ready**

At least the MVP connectors work, data is prepared and stored, profiles
are available, relationships can be reviewed, and semantic models can be
published.

## Phase 3: UI and Design Implementation

### P3-01 --- Implement design tokens and shared components

**What it involves** - Night Black, Moon White, and Bioluminescent Blue
tokens. - Typography and spacing. - Buttons, inputs, cards, tables,
dialogs, badges, and alerts. - Focus and responsive behavior.

**Acceptance criteria** - Components use shared tokens. - Interaction
states are implemented. - Keyboard focus is visible. - Core contrast
checks pass.

**Complexity:** Medium\
**Dependencies:** P1-05

### P3-02 --- Build onboarding and workspace dashboard

**What it involves** - Empty workspace state. - Guided connection
flow. - Recent activity. - Source and dataset summaries. - Onboarding
progress.

**Acceptance criteria** - New user sees a clear first action. -
Dashboard displays real backend state. - Empty, loading, and error
states work.

**Complexity:** Medium\
**Dependencies:** P1-07, P2-06

### P3-03 --- Build data source management UI

**What it involves** - Connector selection. - Connection forms. - Test
connection. - Asset selection. - Sync configuration. - Connection status
and history.

**Acceptance criteria** - User can complete supported source
onboarding. - Secrets are never echoed back. - Errors are actionable. -
Sync status updates from backend state.

**Complexity:** High\
**Dependencies:** P2-06, P2-07

### P3-04 --- Build dataset explorer

**What it involves** - Dataset list. - Schema browser. - Sample
preview. - Column types. - Dataset version and freshness. - Quality
indicators.

**Acceptance criteria** - User can inspect an authorized dataset. -
Preview is paginated and bounded. - Sensitive columns follow access
policy. - Dataset version is visible.

**Complexity:** Medium\
**Dependencies:** P2-10

### P3-05 --- Build understanding and profiling UI

**What it involves** - Profile cards. - Column distribution views. -
Null and distinct statistics. - Data-quality findings. - Schema-change
notices. - Relationship suggestions.

**Acceptance criteria** - Displayed statistics come from backend profile
records. - Suggestions show evidence and status. - User can review
relationship candidates.

**Complexity:** High\
**Dependencies:** P2-10, P2-11

### P3-06 --- Build semantic studio

**What it involves** - Entity editor. - Metric and dimension editor. -
Relationship view. - Formula preview. - Validation messages. - Draft and
published version states.

**Acceptance criteria** - Users can create and edit a draft. - Invalid
definitions show clear errors. - Published version is identifiable. -
Version changes are visible.

**Complexity:** High\
**Dependencies:** P2-12

### P3-07 --- Build AI analytics workspace

**What it involves** - Conversation interface. - Question input. -
Clarification state. - Execution progress. - Result table. - Chart
display. - Source and metric details. - Query inspection panel.

**Acceptance criteria** - User can submit a question. - Progress
reflects actual query state. - Failed queries do not display fabricated
answers. - Result values come from structured backend results.

**Complexity:** High\
**Dependencies:** P4-03, P4-04

### P3-08 --- Build administration UI

**What it involves** - Member management. - Role management. - Audit
events. - Job monitoring. - Usage summaries.

**Acceptance criteria** - Only authorized administrators can access
controls. - Changes are audited. - Tenant data is scoped correctly.

**Complexity:** Medium\
**Dependencies:** P1-07, P2-07

**Phase 3 milestone M3 --- Core user experience ready**

Users can connect sources, inspect datasets, review semantic
definitions, and use the analytics interface once the query services are
integrated.

## Phase 4: Integration and Testing

### P4-01 --- Implement query-engine abstraction

**What it involves** - QueryEngine interface. - DuckDB adapter. -
Dataset manifest resolution. - Connection and resource lifecycle. -
Query cancellation.

**Acceptance criteria** - Query service can execute a reference query
against published Parquet. - Engine implementation can be replaced
without changing agent logic. - Timeouts and resource limits are
applied.

**Complexity:** High\
**Dependencies:** P2-08, P2-09

### P4-02 --- Implement semantic query compiler

**What it involves** - Resolve metrics and dimensions. - Resolve
approved relationships. - Compile filters, grouping, sorting, and
limits. - Validate aggregation and grain. - Bind query parameters.

**Acceptance criteria** - Known semantic queries compile to expected
SQL. - Invalid join paths are rejected. - Metric definitions are used
consistently. - Compilation tests cover edge cases.

**Complexity:** High\
**Dependencies:** P2-12, P4-01

### P4-03 --- Implement SQL validation and query policy

**What it involves** - SQL AST parsing. - Read-only statement
enforcement. - Dataset allowlist. - Tenant authorization. - Row, time,
and result limits. - Query audit.

**Acceptance criteria** - DDL/DML is rejected. - Unauthorized datasets
are rejected. - Multiple-statement and unsupported syntax are safely
handled. - Limits are enforced by the execution service. - Security
tests pass.

**Complexity:** High\
**Dependencies:** P4-01

### P4-04 --- Implement LLM provider abstraction

**What it involves** - Provider interface. - Structured-output
support. - Timeout and retry policies. - Token and cost recording. -
Provider health checks. - Safe context minimization.

**Acceptance criteria** - A test provider and one selected real provider
work. - Provider failures are normalized. - No secrets are sent to the
model. - Structured outputs are validated. - Model and prompt versions
are recorded.

**Complexity:** High\
**Dependencies:** P1-04

### P4-05 --- Implement agent orchestration

**What it involves** - Intent recognition. - Semantic context
retrieval. - Query planning. - Tool registry. - Bounded tool calls. -
Clarification behavior. - Structured execution plans.

**Acceptance criteria** - Agent uses only approved tools. - Ambiguous
questions can trigger clarification. - Agent cannot bypass query
policy. - Failed execution is not described as successful.

**Complexity:** High\
**Dependencies:** P4-02, P4-03, P4-04

### P4-06 --- Implement result explanation and visualization configuration

**What it involves** - Result summarization. - Chart type selection. -
Validated chart configuration. - Data-table rendering contract. - Source
and freshness metadata.

**Acceptance criteria** - Explanations are grounded in returned
results. - Chart configurations pass schema validation. - Unsupported
chart requests degrade gracefully. - Result rows and metric definitions
are traceable.

**Complexity:** Medium\
**Dependencies:** P4-05

### P4-07 --- Build analytics evaluation suite

**What it involves** - Reference business datasets. - Natural-language
question set. - Expected metric semantics. - Expected result fixtures. -
SQL correctness checks. - Explanation grounding checks.

**Acceptance criteria** - Evaluation can run in CI or a controlled
evaluation job. - Model changes can be compared against baseline. -
Incorrect queries and unsupported answers are measurable. - Results are
versioned.

**Complexity:** High\
**Dependencies:** P4-02, P4-05

### P4-08 --- End-to-end and security testing

**What it involves** - Full source-to-answer scenarios. - Tenant
isolation. - Prompt injection. - SQL policy bypass. - File upload
abuse. - Retry and worker crash recovery. - Query limits. - Backup
restore test.

**Acceptance criteria** - Critical end-to-end journeys pass. -
Cross-tenant access attempts fail. - Unsafe SQL is blocked. - Recovery
behavior is documented and tested. - No critical unresolved security
issue remains.

**Complexity:** High\
**Dependencies:** P4-03, P4-05, P4-07

**Phase 4 milestone M4 --- End-to-end analytics works**

A user can connect supported sources, ingest data, approve semantics,
ask a question, execute a validated query, and inspect a grounded
result.

## Phase 5: Polish, Edge Cases and Launch Prep

### P5-01 --- Improve schema drift handling

**What it involves** - Detect added, removed, renamed, and type-changed
columns. - Assess downstream impact. - Preserve previous published
version. - Notify owners.

**Acceptance criteria** - Schema changes create new versions. -
Incompatible changes block affected publication. - Existing published
data remains accessible. - Impacted metrics are identified.

**Complexity:** High\
**Dependencies:** P2-10, P2-12

### P5-02 --- Improve data-quality experience

**What it involves** - Quality summaries. - Quarantine inspection. -
Rule management. - Validation history. - Quality trend views.

**Acceptance criteria** - Users can understand why records were
rejected. - Quality results are version-specific. - No silent data
deletion occurs.

**Complexity:** Medium\
**Dependencies:** P2-09, P2-10

### P5-03 --- Add caching and query performance improvements

**What it involves** - Query cache. - Cache key versioning. -
Pagination. - Query profiling. - Concurrency tuning. - Memory limits.

**Acceptance criteria** - Cache respects tenant and permission
context. - Dataset or semantic version changes invalidate relevant
entries. - Benchmarks document before/after behavior. - Query limits
remain effective.

**Complexity:** High\
**Dependencies:** P4-01, P4-03

### P5-04 --- Add operational dashboards and alerts

**What it involves** - API health. - Worker health. - Sync failure
rates. - Query latency. - LLM cost. - Storage usage. - Alert routing.

**Acceptance criteria** - Operators can identify failing services and
jobs. - Correlation IDs connect logs. - Sensitive values are excluded. -
Alert thresholds are documented.

**Complexity:** Medium\
**Dependencies:** P1-08, P4-08

### P5-05 --- Add backup, recovery, and retention procedures

**What it involves** - Database backups. - Object-storage retention. -
Restore testing. - Tenant deletion workflow. - Secret rotation
procedure. - Recovery documentation.

**Acceptance criteria** - A restore exercise succeeds. - Retention rules
are documented. - Tenant deletion covers metadata and stored artifacts
according to policy. - Recovery responsibilities are clear.

**Complexity:** High\
**Dependencies:** P2-08, P1-06

### P5-06 --- Production deployment and CI/CD

**What it involves** - Production Docker images. - Infrastructure as
code. - Environment separation. - Secret injection. - Database migration
procedure. - Health checks and rollback plan.

**Acceptance criteria** - Deployment is repeatable. - No secrets are
embedded in images. - Migrations are controlled. - Health checks work. -
Rollback procedure is tested.

**Complexity:** High\
**Dependencies:** P5-04, P5-05

### P5-07 --- Accessibility and UX review

**What it involves** - Keyboard navigation. - Focus management. -
Contrast testing. - Screen-reader labels. - Responsive behavior. -
Empty/error/loading state review.

**Acceptance criteria** - Core workflows are keyboard operable. - No
critical contrast issue remains. - Forms have associated labels. -
Mobile and tablet layouts remain usable.

**Complexity:** Medium\
**Dependencies:** P3-01 through P3-08

### P5-08 --- Launch readiness review

**What it involves** - Review open defects. - Verify MVP acceptance
criteria. - Review cost and provider limits. - Confirm privacy and
retention messaging. - Prepare operational runbooks. - Create a
controlled pilot.

**Acceptance criteria** - Critical acceptance tests pass. - No known
critical security issue remains. - Operational owner and escalation
process are defined. - Pilot users can complete the end-to-end workflow.

**Complexity:** Medium\
**Dependencies:** All previous phases

**Phase 5 milestone M5 --- MVP pilot ready**

The platform is deployable, observable, recoverable, secure enough for a
controlled pilot, and has a documented limitation list.

## 2. Dependencies Between Tasks

### 2.1 Main dependency chain

``` text
P1-01 Scope
  -> P1-02 Repository
  -> P1-03 Infrastructure
  -> P1-04 Backend foundation
  -> P1-06 Database
  -> P1-07 Authentication
  -> P1-08 Workers

P1-02 Repository
  -> P1-05 Frontend foundation

P1-04 + P1-08
  -> P2-01 Connector contract
  -> P2-02 PostgreSQL connector
  -> P2-03 File ingestion
  -> P2-04 MySQL connector
  -> P2-05 MongoDB connector

P2-01 + P1-07
  -> P2-06 Source management
  -> P2-07 Ingestion orchestration
  -> P2-08 Storage
  -> P2-09 Preparation
  -> P2-10 Profiling
  -> P2-11 Relationships
  -> P2-12 Semantic engine

P2-12 + P2-08 + P2-09
  -> P4-01 Query engine
  -> P4-02 Semantic compiler
  -> P4-03 Query policy
  -> P4-04 LLM adapter
  -> P4-05 Agent orchestration
  -> P4-06 Result explanation

P4-02 + P4-05
  -> P4-07 Evaluation
  -> P4-08 Security and E2E testing
  -> Phase 5 launch readiness
```

### 2.2 Parallelizable work

-   Frontend design tokens can proceed while backend foundation is being
    built.
-   File upload parsing can proceed alongside database connector
    implementation.
-   Documentation and evaluation fixture preparation can proceed while
    the query engine is developed.
-   Admin UI can be developed after authorization and audit contracts
    exist.
-   Monitoring instrumentation can be added incrementally rather than
    postponed until launch.

## 3. Milestone Markers

  -----------------------------------------------------------------------
  Milestone                           Completion evidence
  ----------------------------------- -----------------------------------
  M1 --- Foundation ready             Authenticated workspace, DB, API,
                                      and workers

  M2 --- Data foundation ready        Connectors, ingestion, storage,
                                      preparation, profiles,
                                      relationships, semantics

  M3 --- UX ready                     Source management, explorer,
                                      semantic studio, analytics
                                      interface

  M4 --- End-to-end analytics         Validated natural-language query
                                      and grounded result

  M5 --- Pilot ready                  Security, recovery, monitoring,
                                      accessibility, deployment
  -----------------------------------------------------------------------

## 4. Definition of Done

A task is not complete merely because code exists.

A task is complete only when: - The requested behavior is implemented. -
Relevant tests exist and pass. - Error and edge cases are handled. -
Security and tenant boundaries are respected. - Logs and diagnostics are
adequate. - Documentation or API contracts are updated. - No unverified
test result is claimed. - Any remaining limitation is recorded.

## 5. Implementation Priority

If development time is constrained, prioritize this thin vertical slice:

1.  Authentication and one workspace.
2.  PostgreSQL plus CSV ingestion.
3.  Raw storage and normalized Parquet.
4.  Schema and profile discovery.
5.  One approved relationship.
6.  One semantic metric.
7.  DuckDB query execution.
8.  One natural-language question with validated SQL.
9.  Result table and chart.
10. Tenant-isolation and query-safety tests.

This slice proves the central product value before expanding connector
coverage or agent complexity.
