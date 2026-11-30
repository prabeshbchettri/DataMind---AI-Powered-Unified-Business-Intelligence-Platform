# Architecture

## AI-Powered Multi-Source Data Analytics Platform

**Architecture status:** Proposed baseline\
**Pattern:** Modular monolith with independently deployed API and
background workers\
**Primary objective:** Reliable, governed analytics across heterogeneous
data sources

## 1. High-Level Architecture Overview

### 1.1 System overview

The platform contains two cooperating operational planes.

**Control plane** - Authentication and organizations. - Workspaces and
memberships. - Data source configurations. - Secret references. -
Ingestion job state. - Metadata catalog. - Semantic definitions. -
Permissions and audit records. - Usage and operational configuration.

**Data plane** - Source extraction. - Raw data landing. - Normalization
and transformation. - Data-quality validation. - Analytical dataset
publication. - Profiling and relationship discovery. - Query
execution. - Result materialization.

The AI orchestration layer coordinates approved capabilities in the
control and data planes. It does not own the underlying data, calculate
authoritative business metrics itself, or receive unrestricted database
access.

### 1.2 Logical architecture

``` text
Users
  |
  v
Next.js Web Application
  |
  v
FastAPI API Gateway / Application Services
  |
  +---- Authentication and Tenant Authorization
  |
  +---- PostgreSQL Control Plane
  |       Organizations, workspaces, sources, jobs,
  |       metadata, semantic models, query history, audit
  |
  +---- Redis / Background Job Dispatch
          |
          v
      Celery Workers
          |
          +---- Connector Registry
          |       PostgreSQL / MySQL / MongoDB / CSV / Excel
          |
          +---- Raw Landing (Object Storage)
          |
          +---- Preparation and Validation
          |
          +---- Parquet Analytical Storage
          |
          +---- Understanding and Profiling
          |
          +---- Relationship Discovery
          |
          +---- Semantic Model Services

Natural Language Request
  |
  v
Agent Orchestrator
  |
  +---- Intent and Context Retrieval
  +---- Semantic Query Planning
  +---- Query Compilation
  +---- SQL AST Validation and Policy Checks
  |
  v
Analytical Query Service
  |
  v
DuckDB / Parquet
  |
  v
Structured Result + Lineage + Execution Metadata
  |
  v
AI Explanation / Chart Configuration
  |
  v
Next.js Results Interface
```

### 1.3 Architectural boundaries

-   Frontend components must not connect directly to customer databases.
-   API routes must not contain long-running ingestion or profiling
    implementations.
-   Workers must not depend on HTTP request lifetimes.
-   AI agents must call typed application tools rather than arbitrary
    database connections.
-   Query execution must independently enforce authorization.
-   Analytical records must not be stored indiscriminately in the
    application metadata database.
-   Modules communicate through explicit interfaces and domain events.
-   The initial deployment may use one repository and shared codebase,
    but API and worker processes run separately.

## 2. Technology Stack

The choices below are the recommended baseline, not a requirement to
install every listed tool in the first commit.

### 2.1 Frontend

  -----------------------------------------------------------------------
  Technology        Role              Reason            Trade-off
  ----------------- ----------------- ----------------- -----------------
  Next.js           Web application   Routing, server   More conventions
                    framework         rendering,        than a minimal
                                      application       SPA
                                      structure         

  React             UI component      Mature ecosystem  Requires
                    model             and interactive   disciplined state
                                      interfaces        management

  TypeScript        Frontend language Typed API         Additional type
                                      contracts and     definitions
                                      safer refactoring 

  Tailwind CSS      Styling           Consistent        Requires design
                                      utility-based     tokens and
                                      styling           component
                                                        discipline

  shadcn/ui         Component         Accessible,       Components are
                    foundation        customizable      maintained in the
                                      primitives        repository

  TanStack Query    Server state      Caching, retries, Must define cache
                                      invalidation,     keys carefully
                                      loading state     

  React Hook Form   Forms             Efficient form    Additional
                                      state and         library
                                      validation        

  Zod               Frontend          Runtime           Schemas may need
                    validation        validation and    alignment with
                                      typed schemas     backend

  Apache ECharts or Charts            Interactive       Bundle size and
  Plotly                              analytical        configuration
                                      visualization     complexity
  -----------------------------------------------------------------------

### 2.2 Backend

  ---------------------------------------------------------------------------------
  Technology        Role                     Reason               Trade-off
  ----------------- ------------------------ -------------------- -----------------
  Python            Main backend language    Data ecosystem and   Runtime
                                             AI integrations      performance may
                                                                  require optimized
                                                                  libraries

  FastAPI           HTTP API                 Typed endpoints,     Long-running
                                             OpenAPI, async       tasks still need
                                             support              workers

  Pydantic          Validation and contracts Structured           Validation models
                                             request/response     must be
                                             models               maintained

  SQLAlchemy 2      Application DB access    Mature ORM and SQL   Requires clear
                                             expression support   session
                                                                  boundaries

  Alembic           Migrations               Version-controlled   Migrations need
                                             schema changes       review and
                                                                  testing

  SQLGlot           SQL                      AST-level query      Does not replace
                    parsing/transformation   inspection           authorization or
                                                                  execution
                                                                  controls

  Polars / PyArrow  Data processing          Efficient columnar   Learning and
                                             processing and       compatibility
                                             Parquet              considerations

  Pandas            Select file/data         Broad ecosystem and  Can consume
                    operations               Excel compatibility  substantial
                                                                  memory

  DuckDB            Initial analytics engine Local analytical SQL Concurrency and
                                             over Parquet and     process model
                                             other sources        must be designed
                                                                  carefully
  ---------------------------------------------------------------------------------

### 2.3 Application and analytical storage

**PostgreSQL** - Stores users' organization/workspace references, source
configurations, job metadata, schemas, profiles, semantic definitions,
query history, permissions, and audit records. - Does not serve as the
default warehouse for all customer records.

**Object storage** - S3-compatible storage in production. - MinIO or an
equivalent service for local development. - Stores raw files, raw
extraction batches, Parquet datasets, quarantined data, and large result
artifacts.

**Parquet** - Columnar analytical file format. - Used for normalized and
published datasets. - Dataset manifests record schema version,
partitioning, storage location, and publication state.

**DuckDB** - Initial analytical query engine. - Runs in controlled
worker/query processes. - Query concurrency, memory, and process
isolation must be load-tested. - Keep an engine interface so a future
ClickHouse or other engine can be added.

### 2.4 Background processing

  -----------------------------------------------------------------------
  Technology        Role              Reason            Trade-off
  ----------------- ----------------- ----------------- -----------------
  Redis             Broker/cache      Familiar and fast Not the durable
                                                        source of job
                                                        truth

  Celery            Task workers      Mature Python     Complex workflows
                                      task ecosystem    need careful
                                                        state handling

  Celery Beat       Basic schedules   Simple scheduled  Not a full data
                                      task dispatch     orchestrator

  Dagster           Future data       Asset lineage and Adds operational
                    orchestration     pipeline          complexity
                                      visibility        

  Temporal          Future durable    Durable state and Additional
                    workflows         recovery for      service and
                                      long-running      learning curve
                                      workflows         
  -----------------------------------------------------------------------

PostgreSQL remains the durable source of job state. Use idempotent
tasks, checkpoints, bounded retries, and a transactional outbox for
important events.

### 2.5 Authentication and security

-   Clerk Organizations may provide hosted authentication and
    organization membership.
-   Backend authorization remains authoritative.
-   Secrets are stored through AWS Secrets Manager or an equivalent
    secrets provider.
-   KMS or equivalent key management supports envelope encryption.
-   TLS is required for network communication.
-   PostgreSQL Row-Level Security may provide an additional isolation
    boundary.
-   Audit records capture sensitive administrative and data-access
    events.

### 2.6 AI and third-party APIs

Create an internal provider interface rather than coupling application
services to a vendor SDK.

``` python
class LLMProvider:
    def generate_structured(self, request, response_schema):
        raise NotImplementedError

    def generate_text(self, request):
        raise NotImplementedError

    def health_check(self):
        raise NotImplementedError
```

Possible adapters: - OpenAI. - Google Gemini. - NVIDIA NIM. - Local
model runtime.

Provider selection must be based on evaluation, structured-output
reliability, data handling terms, latency, availability, and cost.

AI tasks: - Dataset and column descriptions. - Ambiguous business
terminology interpretation. - Intent classification. - Query planning. -
Tool selection. - Result explanation. - Chart configuration suggestions.

Deterministic services: - Statistics. - Data validation. - Relationship
evidence calculations. - Authorization. - SQL parsing and policy
enforcement. - Query execution. - Aggregations and financial
calculations.

Embeddings and a vector database are not mandatory for MVP. PostgreSQL
indexes and full-text search should be evaluated first. pgvector or
Qdrant can be added when semantic retrieval of documentation and
business context demonstrates measurable value.

### 2.7 Hosting and DevOps

Recommended production baseline: - AWS ECS Fargate for API and worker
containers. - Amazon RDS for PostgreSQL. - Amazon S3 for object
storage. - Amazon ElastiCache for Redis. - AWS Secrets Manager and
KMS. - CloudWatch plus OpenTelemetry instrumentation. - GitHub Actions
for CI/CD. - Terraform for infrastructure as code. - Docker for local
and production images.

Kubernetes is not required for the MVP. Reassess only when workload
scheduling, service count, portability, or platform requirements justify
it.

## 3. Folder Structure

``` text
nexus-analytics/
|
|-- frontend/
|   |-- app/
|   |   |-- (auth)/
|   |   |-- (workspace)/
|   |   |-- api/                    # Only if a frontend server route is needed
|   |   |-- layout.tsx
|   |   |-- page.tsx
|   |   `-- globals.css
|   |
|   |-- components/
|   |   |-- ui/                     # Shared primitive UI components
|   |   |-- layout/                 # Navigation, sidebar, header
|   |   `-- feedback/               # Empty, loading, error states
|   |
|   |-- features/
|   |   |-- auth/
|   |   |-- workspaces/
|   |   |-- data-sources/
|   |   |-- ingestion/
|   |   |-- datasets/
|   |   |-- profiling/
|   |   |-- relationships/
|   |   |-- semantic-models/
|   |   |-- analytics-chat/
|   |   |-- dashboards/
|   |   `-- administration/
|   |
|   |-- lib/                        # Shared frontend utilities
|   |-- hooks/                      # Reusable React hooks
|   |-- services/                   # Typed backend API clients
|   |-- types/                      # Shared frontend types
|   `-- tests/
|
|-- backend/
|   |-- app/
|   |   |-- main.py                 # FastAPI application entry point
|   |   |
|   |   |-- api/
|   |   |   |-- dependencies.py     # Authentication, DB, tenant dependencies
|   |   |   |-- middleware.py       # Request IDs, security headers
|   |   |   `-- v1/
|   |   |       |-- router.py
|   |   |       `-- endpoints/      # Thin HTTP endpoint adapters
|   |   |
|   |   |-- core/
|   |   |   |-- config.py           # Environment-backed settings
|   |   |   |-- database.py         # SQLAlchemy engine/session
|   |   |   |-- security.py         # Authorization primitives
|   |   |   |-- logging.py
|   |   |   |-- exceptions.py
|   |   |   `-- events.py           # Event envelope and publishing
|   |   |
|   |   |-- modules/
|   |   |   |-- organizations/
|   |   |   |-- workspaces/
|   |   |   |-- connections/
|   |   |   |-- ingestion/
|   |   |   |-- storage/
|   |   |   |-- preparation/
|   |   |   |-- metadata/
|   |   |   |-- profiling/
|   |   |   |-- relationships/
|   |   |   |-- semantics/
|   |   |   |-- query_engine/
|   |   |   |-- agents/
|   |   |   |-- visualization/
|   |   |   |-- governance/
|   |   |   `-- observability/
|   |   |
|   |   `-- workers/
|   |       |-- celery_app.py
|   |       |-- ingestion_tasks.py
|   |       |-- preparation_tasks.py
|   |       |-- profiling_tasks.py
|   |       `-- analytics_tasks.py
|   |
|   `-- tests/
|       |-- unit/
|       |-- integration/
|       |-- contract/
|       |-- security/
|       `-- evaluation/
|
|-- connectors/
|   |-- base.py                     # Connector protocol and capability model
|   |-- registry.py
|   |-- postgresql/
|   |-- mysql/
|   |-- mongodb/
|   |-- csv/
|   `-- excel/
|
|-- storage/
|   |-- manifests/
|   |-- parquet/
|   `-- local/                      # Development-only storage adapters
|
|-- infrastructure/
|   |-- docker/
|   |-- terraform/
|   |-- monitoring/
|   `-- scripts/
|
|-- migrations/                     # Alembic migration environment
|-- docs/
|   |-- architecture/
|   |-- api/
|   |-- data-contracts/
|   |-- security/
|   `-- decisions/                  # Architecture Decision Records
|
|-- scripts/
|-- .env.example
|-- .gitignore
|-- docker-compose.yml
|-- Makefile
|-- pyproject.toml
|-- package.json                   # Only if using a root workspace
`-- README.md
```

### 3.1 Module internal pattern

A backend module should generally follow:

``` text
module_name/
  __init__.py
  models.py          # Persistence models, if owned by module
  schemas.py         # Pydantic request/response contracts
  repository.py      # Database persistence operations
  service.py         # Business use cases
  interfaces.py      # Public module contracts
  events.py          # Module-owned event definitions
  tasks.py           # Background task entry points, if needed
  exceptions.py
  tests/
```

Do not create empty files just to match the tree. Add files when a real
responsibility exists.

## 4. How the Parts Connect

### 4.1 Source connection flow

1.  Frontend submits a source configuration over HTTPS.
2.  FastAPI authenticates the user and resolves the active
    organization/workspace.
3.  Authorization verifies that the user can create a connection.
4.  The connection service validates the connector type and
    configuration.
5.  Credentials are sent to the secrets provider.
6.  PostgreSQL stores non-secret connection metadata and a secret
    reference.
7.  A connector worker tests connectivity.
8.  Schema discovery retrieves available assets.
9.  The frontend displays assets for selection.

### 4.2 Ingestion flow

1.  User requests a sync.
2.  API creates a durable sync-run record in PostgreSQL.
3.  A transactional outbox event is written in the same transaction.
4.  An outbox publisher dispatches the job.
5.  Celery worker loads the source configuration and secret reference.
6.  Connector extracts data.
7.  Raw artifacts are stored in object storage.
8.  Preparation transforms data into standardized records.
9.  Validation checks run.
10. Invalid records are quarantined with reasons.
11. A dataset version and manifest are created.
12. Publication atomically updates the current published version.
13. The job is marked successful.
14. Metadata and profiling jobs are triggered.

### 4.3 Understanding flow

1.  Read the published dataset manifest.
2.  Register schema and source lineage.
3.  Calculate profiles with deterministic code.
4.  Detect candidate keys and relationships.
5.  Generate optional AI descriptions from safe metadata.
6.  Store profile and suggestion records.
7.  Notify the user that understanding is ready.
8.  User reviews and approves important mappings.

### 4.4 Semantic flow

1.  User creates or edits a semantic model.
2.  The service validates dataset and column references.
3.  Metric expressions are parsed and validated.
4.  Relationship paths and aggregation behavior are checked.
5.  A draft version is stored.
6.  Authorized reviewer approves publication.
7.  A new immutable published version becomes active.
8.  Query services resolve requests against that version.

### 4.5 Natural-language query flow

1.  User submits a question.
2.  API authenticates and authorizes the request.
3.  Agent retrieves relevant published semantic definitions and
    metadata.
4.  Intent is classified.
5.  Ambiguity is resolved through a clarification question if necessary.
6.  Agent produces a structured analytical plan.
7.  Query compiler produces SQL or an engine-specific plan.
8.  SQL parser and policy engine validate it.
9.  Query service enforces resource limits and executes.
10. Structured result and execution metadata are returned.
11. Explanation model receives only the approved result and necessary
    context.
12. Chart configuration is generated from the result schema.
13. Query history, model version, lineage, and audit metadata are
    persisted.
14. Frontend renders the answer.

### 4.6 Error and retry behavior

-   Transient network and rate-limit errors: bounded exponential backoff
    with jitter.
-   Invalid credentials: stop retrying and request reconnection.
-   Malformed file: reject or quarantine with actionable diagnostics.
-   Schema drift: create a new schema version and assess compatibility.
-   Worker crash: retry from a safe checkpoint.
-   Duplicate task delivery: idempotent processing.
-   Failed publication: retain the previous published version.
-   SQL policy rejection: do not execute; return a safe explanation.
-   Query timeout: cancel and preserve execution status.
-   LLM outage: use a configured fallback only if it meets data policy
    and evaluation requirements; otherwise return a clear error.
-   Outbox publishing failure: retry until acknowledged; do not lose the
    durable event.

## 5. API Structure

Base path: `/api/v1`

All endpoints require authentication unless explicitly marked public.
Tenant and workspace authorization must be enforced server-side.

### 5.1 Authentication and workspaces

  Method   Endpoint                       Purpose
  -------- ------------------------------ ----------------------------
  GET      `/workspaces`                  List accessible workspaces
  POST     `/workspaces`                  Create workspace
  GET      `/workspaces/{workspace_id}`   Retrieve workspace
  GET      `/members`                     List members
  POST     `/invitations`                 Invite member
  PATCH    `/members/{member_id}/role`    Change role

### 5.2 Data sources

  -------------------------------------------------------------------------------
  Method                  Endpoint                        Purpose
  ----------------------- ------------------------------- -----------------------
  GET                     `/connectors`                   List supported
                                                          connector types

  POST                    `/sources`                      Register source

  POST                    `/sources/test`                 Test configuration
                                                          without persisting,
                                                          where supported

  GET                     `/sources`                      List sources

  GET                     `/sources/{source_id}`          Source details

  PATCH                   `/sources/{source_id}`          Update source

  DELETE                  `/sources/{source_id}`          Disable or delete
                                                          source

  GET                     `/sources/{source_id}/assets`   Discover/list source
                                                          assets
  -------------------------------------------------------------------------------

### 5.3 Ingestion

  Method   Endpoint                              Purpose
  -------- ------------------------------------- --------------------
  POST     `/sources/{source_id}/syncs`          Start sync
  GET      `/syncs/{sync_id}`                    Sync status
  GET      `/syncs/{sync_id}/logs`               Sync diagnostics
  POST     `/syncs/{sync_id}/retry`              Retry eligible run
  POST     `/syncs/{sync_id}/cancel`             Cancel run
  GET      `/sources/{source_id}/sync-history`   Sync history

### 5.4 Datasets and understanding

  Method   Endpoint                           Purpose
  -------- ---------------------------------- -------------------------
  GET      `/datasets`                        List datasets
  GET      `/datasets/{dataset_id}`           Dataset detail
  GET      `/datasets/{dataset_id}/schema`    Schema and columns
  GET      `/datasets/{dataset_id}/preview`   Authorized sample rows
  POST     `/datasets/{dataset_id}/profile`   Request profiling
  GET      `/datasets/{dataset_id}/profile`   Profile result
  GET      `/relationships/suggestions`       Candidate relationships
  POST     `/relationships/{id}/approve`      Approve suggestion
  POST     `/relationships/{id}/reject`       Reject suggestion

### 5.5 Semantic models

  Method   Endpoint                             Purpose
  -------- ------------------------------------ ---------------------
  GET      `/semantic-models`                   List models
  POST     `/semantic-models`                   Create model
  GET      `/semantic-models/{id}`              Model details
  POST     `/semantic-models/{id}/metrics`      Add metric
  PATCH    `/metrics/{id}`                      Update metric draft
  POST     `/semantic-models/{id}/dimensions`   Add dimension
  POST     `/semantic-models/{id}/validate`     Validate draft
  POST     `/semantic-models/{id}/publish`      Publish version
  GET      `/semantic-models/{id}/lineage`      Retrieve lineage

### 5.6 Analytics

  -----------------------------------------------------------------------------------------
  Method                  Endpoint                                  Purpose
  ----------------------- ----------------------------------------- -----------------------
  POST                    `/analytics/ask`                          Submit natural-language
                                                                    request

  GET                     `/analytics/queries/{query_id}`           Query status and
                                                                    metadata

  GET                     `/analytics/queries/{query_id}/results`   Retrieve paginated
                                                                    results

  POST                    `/analytics/queries/{query_id}/cancel`    Cancel execution

  GET                     `/analytics/history`                      Query history

  POST                    `/analytics/saved-queries`                Save query

  GET                     `/analytics/saved-queries`                List saved queries
  -----------------------------------------------------------------------------------------

### 5.7 Standard API behavior

-   Use Pydantic response models.
-   Use consistent error envelopes.
-   Use pagination for collections.
-   Use idempotency keys for operations that may be retried.
-   Return `202 Accepted` for asynchronous operations.
-   Return a job/query identifier and status URL.
-   Include request and correlation IDs.
-   Do not expose internal stack traces or secret values.

Example asynchronous response:

``` json
{
  "id": "sync_123",
  "status": "queued",
  "status_url": "/api/v1/syncs/sync_123",
  "created_at": "2026-11-30T05:00:00Z"
}
```

Example error:

``` json
{
  "error": {
    "code": "SOURCE_AUTHENTICATION_FAILED",
    "message": "The source could not be authenticated.",
    "request_id": "req_123",
    "retryable": false
  }
}
```

## 6. Third-Party Integrations

  -----------------------------------------------------------------------
  Integration             Purpose                 Boundary
  ----------------------- ----------------------- -----------------------
  Clerk or equivalent     User authentication and Backend verifies
                          organization membership identity and
                                                  authorization

  PostgreSQL              Application state and   Tenant-aware access
                          metadata                

  Redis                   Cache and task broker   Not authoritative job
                                                  storage

  S3 / MinIO              Raw and analytical      Private buckets and
                          artifacts               scoped access

  LLM providers           Interpretation and      Provider adapter and
                          planning                data minimization

  AWS Secrets Manager     Source credentials      Store references in
                                                  application DB

  KMS                     Encryption key          No plaintext secrets in
                          management              logs

  OpenTelemetry           Traces and metrics      No sensitive payloads
                                                  in telemetry

  Email provider          Invitations and         Send only necessary
                          notifications           information

  GitHub Actions          CI/CD                   Protected deployment
                                                  credentials
  -----------------------------------------------------------------------

### 6.1 Connector security

For customer-hosted databases: - Prefer TLS. - Use least-privilege
source accounts. - Require read-only permissions for analytics. - Avoid
public exposure where possible. - Consider an outbound-only connector
agent for private networks in a later release. - Never log connection
strings or credentials.

### 6.2 AI provider boundary

The AI provider receives only the minimum context necessary: - Approved
semantic definitions. - Relevant schema descriptions. - User question. -
Authorized and appropriately minimized query results.

It must not receive source credentials or unrestricted customer records.

## 7. Architecture Decision Records

### ADR-001: Modular monolith first

**Decision:** Keep domain modules in one repository and deploy API and
workers as separate processes.

**Reason:** Faster iteration, simpler local development, fewer
distributed-system failure modes.

**Revisit when:** Independent module scaling, ownership, deployment, or
isolation requirements justify service extraction.

### ADR-002: Separate application and analytical storage

**Decision:** PostgreSQL stores control-plane data; Parquet/object
storage holds analytical datasets.

**Reason:** Different access patterns, data volume, and lifecycle.

### ADR-003: DuckDB as initial query engine

**Decision:** Use DuckDB behind a query-engine interface.

**Reason:** Fast local analytical development with Parquet.

**Risk:** Concurrency and process limitations require workload isolation
and testing.

### ADR-004: Human approval for inferred semantics

**Decision:** Relationship and metric suggestions remain drafts until
approved where business correctness matters.

**Reason:** Similar technical structures do not guarantee identical
business meaning.

### ADR-005: AI is not the authority for computation or security

**Decision:** Deterministic services perform calculations,
authorization, validation, and execution.

**Reason:** Reproducibility, safety, and auditability.

### ADR-006: Versioned dataset and semantic publication

**Decision:** Publish immutable versions and update the active pointer
only after validation.

**Reason:** Reproducibility and rollback.

## 8. Operational Requirements

-   Database migrations run as controlled deployment steps.
-   Object storage uses private access and lifecycle policies.
-   Worker concurrency is configured independently from API concurrency.
-   Analytical queries have explicit time, memory, and result-size
    limits.
-   Backups are tested through restore exercises.
-   Logs include tenant-safe identifiers but exclude sensitive values.
-   All production secrets are injected through managed secret systems.
-   Deployments support health checks and graceful worker shutdown.
-   CI runs lint, type checks, unit tests, integration tests, security
    checks, and analytics evaluations.
