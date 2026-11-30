# Product Requirements Document (PRD)

## AI-Powered Multi-Source Data Analytics Platform

**Document status:** Initial product specification\
**Product stage:** Pre-implementation / MVP definition\
**Primary audience:** Product owner, vibe-coding agent, software
engineers, QA, and future contributors

## 1. Project Title and One-Line Summary

### Project title

**Nexus Analytics --- AI-Powered Unified Business Intelligence
Platform**

The working name is provisional and can be changed without affecting the
architecture.

### One-line summary

A multi-tenant analytics platform that connects databases and business
files, prepares and understands data from multiple sources, builds
governed business semantics, and lets users explore reliable insights
through natural-language analytics, tables, charts, and reports.

## 2. Problem Statement

### 2.1 The problem

Businesses commonly keep operational information in separate systems:

-   PostgreSQL or MySQL for transactional records.
-   MongoDB for application events and semi-structured documents.
-   Excel workbooks for manually maintained reports.
-   CSV exports from accounting, marketing, sales, or third-party
    applications.
-   Additional APIs and data platforms in later releases.

The information is fragmented. Column names, data types, identifiers,
time zones, business definitions, and update schedules may differ. A
business owner who wants to answer a simple question may need an analyst
or engineer to locate the correct tables, understand relationships,
write SQL, reconcile definitions, and create a visualization.

Traditional dashboards also require users to know in advance which
metrics and reports they need. A chatbot connected directly to databases
is not a sufficient solution: it can misunderstand business definitions,
generate unsafe SQL, overlook data quality, or provide plausible but
incorrect explanations.

### 2.2 The product solution

The platform provides an end-to-end workflow:

1.  Connect authorized data sources.
2.  Extract and preserve source data.
3.  Normalize, validate, and publish analytical datasets.
4.  Discover schemas, data profiles, candidate keys, and relationships.
5.  Propose business entities, dimensions, and metrics.
6.  Let authorized users review and approve important semantic
    definitions.
7.  Translate natural-language questions into governed analytical plans.
8.  Validate and execute queries through a controlled analytical engine.
9.  Present results as explanations, tables, charts, and reusable
    reports.
10. Preserve lineage, freshness, query history, and audit information.

### 2.3 Core product principles

-   Trustworthy calculations are more important than impressive AI
    demonstrations.
-   Deterministic software performs extraction, validation, calculation,
    authorization, and query execution.
-   AI assists with interpretation, mapping suggestions, planning, and
    explanation.
-   Suggested relationships and business definitions are not
    automatically trusted.
-   Every answer should be traceable to source datasets, metric
    definitions, filters, and query execution metadata.
-   Customer data and credentials must be isolated and protected.
-   The product should be useful to non-technical users without
    preventing analysts from inspecting technical details.

## 3. Goals and Success Metrics

Metrics below are proposed acceptance targets for the MVP. They must be
validated against representative workloads before being advertised as
service guarantees.

### 3.1 Product goals

  -----------------------------------------------------------------------
  Goal                    Description             MVP success evidence
  ----------------------- ----------------------- -----------------------
  Simple source           Let users connect       A first-time user can
  onboarding              common databases and    complete a guided
                          upload files            connection and see
                                                  discovered assets

  Reliable ingestion      Extract and preserve    Job history,
                          data without silent     checkpoints, retries,
                          loss                    and row-count
                                                  reconciliation are
                                                  available

  Unified data            Make technical datasets Schema, profile,
  understanding           understandable          quality findings, and
                                                  candidate relationships
                                                  are visible

  Governed business       Define consistent       Users can review,
  meaning                 metrics and dimensions  validate, version, and
                                                  publish semantic
                                                  definitions

  Trustworthy             Answer supported        Evaluation questions
  natural-language        business questions with return correct results
  analytics               executed calculations   and traceable evidence

  Useful visualization    Make results            Results can be shown as
                          understandable and      tables and basic chart
                          reusable                types

  Secure multi-tenancy    Keep organizations'     Automated tests
                          information isolated    demonstrate
                                                  cross-tenant access is
                                                  denied

  Operational visibility  Make failures           Logs, metrics, job
                          diagnosable             status, and correlation
                                                  IDs are available
  -----------------------------------------------------------------------

### 3.2 Proposed quality targets

  -----------------------------------------------------------------------
  Area                                Initial target / rule
  ----------------------------------- -----------------------------------
  Ordinary metadata API latency       Target p95 below 300 ms under the
                                      agreed test load, excluding
                                      external provider latency

  Small warmed analytical queries     Aim for p95 below 3 seconds on the
                                      reference dataset

  Long-running analytics              Execute asynchronously with status
                                      and cancellation support

  Availability                        Initial operational target of 99.5%
                                      monthly, subject to deployment
                                      maturity

  Ingestion correctness               No silently skipped records;
                                      reconcile source and destination
                                      counts where feasible

  Retry safety                        Reprocessing a job must not create
                                      duplicate published records

  Security                            TLS in transit, encrypted storage,
                                      secret references, and tenant
                                      authorization

  Auditability                        Record source changes, permission
                                      changes, semantic publication, and
                                      query execution

  AI answer correctness               Evaluate against a versioned test
                                      set; do not rely on subjective
                                      demonstrations

  Accessibility                       Meet WCAG 2.2 AA for key user
                                      journeys where practical
  -----------------------------------------------------------------------

### 3.3 Product analytics

Track:

-   Time from account creation to first connected source.
-   Percentage of connection attempts that succeed.
-   Ingestion completion and retry rates.
-   Number of datasets successfully profiled.
-   Percentage of suggested relationships approved or rejected.
-   Number of published semantic metrics.
-   Query success rate and query latency.
-   Analytics answer correctness on the evaluation suite.
-   Percentage of answers with complete lineage.
-   User return rate and saved-query/dashboard usage.
-   LLM cost per successful analytical request.

## 4. Target Users

### 4.1 Small business owner or operator

**Technical level:** Low to medium.

**Needs:** - Connect business systems without writing code. - Ask
questions in ordinary language. - Understand sales, customers, products,
operations, and trends. - See clear explanations and visualizations. -
Know when data is stale or incomplete.

**Product experience:** Guided onboarding, simple language, useful
defaults, and visible trust indicators.

### 4.2 Business analyst

**Technical level:** Medium to high.

**Needs:** - Inspect datasets and column profiles. - Review
relationships and metric definitions. - Run and save analytical
questions. - Inspect SQL and query results. - Build reusable dashboards
and reports.

**Product experience:** Dataset explorer, semantic studio, query
details, filters, and export options.

### 4.3 Data engineer

**Technical level:** High.

**Needs:** - Configure sources and sync modes. - Inspect schema drift,
failed jobs, checkpoints, and logs. - Diagnose transformation and
data-quality problems. - Understand lineage and dataset versions.

**Product experience:** Technical metadata, job logs, validation
details, and operational controls.

### 4.4 Organization administrator

**Technical level:** Low to high.

**Needs:** - Manage members and roles. - Control source access. - Review
audit events. - Manage retention and usage limits. - Keep organization
data isolated.

**Product experience:** Organization settings, user management,
policies, and usage overview.

## 5. Core Features

### 5.1 Identity, organizations, and workspaces

-   User registration and authentication.
-   Organization creation and membership.
-   Workspace creation and selection.
-   Invitations and role assignment.
-   Tenant-aware authorization on every protected backend operation.
-   Organization and workspace settings.

### 5.2 Data source management

MVP source types:

-   PostgreSQL.
-   CSV upload.
-   Excel workbook upload.

Planned connector support:

-   MySQL.
-   MongoDB.
-   Additional SQL databases, APIs, and cloud sources after the
    connector contract is stable.

Features:

-   Create, test, edit, disable, and delete connections.
-   Store credentials through a secrets provider; never store plaintext
    credentials.
-   Discover schemas, tables, views, collections, worksheets, and files.
-   Let users select assets for ingestion.
-   Show connection health and last successful synchronization.
-   Show connector capabilities such as incremental extraction support.

### 5.3 Ingestion and synchronization

-   Initial full extraction.
-   Scheduled synchronization where supported.
-   Incremental extraction using a reliable source cursor.
-   Future CDC support for selected database connectors.
-   Background jobs with progress and status.
-   Retry with exponential backoff and jitter for transient errors.
-   Cancellation where safe.
-   Checkpoints and replay-safe processing.
-   Ingestion history and diagnostic logs.
-   Source-to-target row-count reconciliation where possible.

### 5.4 Raw storage and data preparation

-   Preserve original files or extracted raw batches.
-   Normalize data into consistent internal representations.
-   Convert source data types safely.
-   Preserve source metadata and extraction timestamps.
-   Handle nested MongoDB documents without destructive flattening.
-   Detect duplicates and invalid records.
-   Quarantine rejected records with reasons.
-   Track transformation versions.
-   Publish validated dataset versions atomically.

### 5.5 Analytical storage

-   Store analytical files in Parquet.
-   Use object storage with tenant-aware paths and access controls.
-   Organize data conceptually into Bronze, Silver, and Gold zones.
-   Use DuckDB as the initial analytical query engine.
-   Keep analytical storage independent from the application metadata
    database.
-   Record storage locations and dataset versions in PostgreSQL.

### 5.6 Understanding and profiling

-   Discover tables, columns, data types, and source constraints.
-   Calculate row counts, null rates, distinct counts, distributions,
    minimums, maximums, and other useful statistics.
-   Detect likely identifiers and candidate keys.
-   Identify potential date, numeric, categorical, and sensitive
    columns.
-   Detect schema changes.
-   Identify potential anomalies and data-quality issues.
-   Generate human-readable descriptions with AI assistance.
-   Show evidence and confidence for generated interpretations.

### 5.7 Cross-source relationship discovery

-   Compare candidate columns across datasets.
-   Check compatible types, uniqueness, value overlap, and referential
    coverage.
-   Suggest one-to-one, one-to-many, and other supported relationship
    types.
-   Show evidence and confidence.
-   Allow authorized users to approve, reject, edit, or revoke mappings.
-   Preserve relationship history and provenance.
-   Do not join datasets solely because column names match.

### 5.8 Semantic layer

-   Define business entities such as Customer, Order, Product, and
    Employee.
-   Define dimensions such as Date, Region, and Product Category.
-   Define measures and metrics such as Revenue, Order Count, and
    Average Order Value.
-   Store exact formulas, filters, aggregation behavior, units, grain,
    and time semantics.
-   Maintain synonyms and business glossary terms.
-   Define approved relationships.
-   Validate metric references and join paths.
-   Version and publish semantic models.
-   Require review for material business definitions.

### 5.9 Governed query and execution engine

-   Convert semantic requests into an analytical query plan.
-   Generate SQL through controlled templates or model-assisted
    generation.
-   Parse and validate SQL before execution.
-   Enforce tenant and dataset permissions.
-   Use read-only execution permissions.
-   Apply timeouts, row limits, memory limits, and concurrency limits.
-   Support asynchronous execution and cancellation.
-   Return structured results and execution metadata.
-   Cache safe, version-aware results.
-   Store query history and lineage.

### 5.10 AI analytics assistant

-   Natural-language intent detection.
-   Context retrieval from approved metadata and semantic models.
-   Clarifying questions for ambiguous requests.
-   Query planning.
-   Controlled tool invocation.
-   Result interpretation grounded in actual query results.
-   Follow-up questions using conversation context.
-   Chart recommendations based on structured results.
-   Explanation of filters, metric definitions, freshness, and
    limitations.
-   Provider abstraction so models can be changed without rewriting
    business logic.

### 5.11 Visualization and reporting

MVP: - Data tables. - KPI cards. - Bar charts. - Line charts. - Pie
charts where appropriate. - Basic filters and sorting. - Saved
queries. - Query history.

Later: - Dashboard builder. - Scheduled reports. - Email
notifications. - Export formats. - Shared dashboards and collaboration.

### 5.12 Governance and administration

-   Role-based access control.
-   Tenant and workspace isolation.
-   Column classification and masking foundations.
-   Secret management.
-   Audit events.
-   Data retention policies.
-   Usage and query limits.
-   Operational health and job monitoring.
-   User-visible data freshness indicators.

## 6. Out of Scope

The following are explicitly excluded from the first MVP:

-   Autonomous modification of customer source databases.
-   INSERT, UPDATE, DELETE, DROP, or other destructive AI-generated
    source queries.
-   A full enterprise data warehouse replacement.
-   A general-purpose ETL marketplace with hundreds of connectors.
-   Real-time CDC for every supported database.
-   Fully autonomous acceptance of inferred relationships and metrics.
-   Predictive machine learning and forecasting as core MVP
    requirements.
-   Automatic business actions such as refunds, payments, or inventory
    changes.
-   A custom LLM foundation model.
-   Training models on customer data.
-   Kubernetes-based infrastructure unless scale requires it.
-   Complex multi-agent autonomy.
-   Full enterprise compliance certification claims before the controls
    and audits exist.
-   Native mobile applications.
-   Public multi-tenant sharing of customer datasets.

## 7. Assumptions and Dependencies

### 7.1 Product assumptions

-   The product is a multi-tenant SaaS application.
-   Users have authorization to connect the sources they provide.
-   Initial analytics are read-only.
-   Users select which source assets should be ingested.
-   Some relationships and metric definitions require human approval.
-   Data freshness depends on connector capability and configured
    schedule.
-   The first release targets small-to-medium datasets and controlled
    workloads.
-   A single organization may contain multiple workspaces and users.

### 7.2 Technical assumptions

-   Python is the primary backend and data-processing language.
-   PostgreSQL stores application state and metadata.
-   Parquet and object storage hold analytical datasets.
-   DuckDB is the initial analytical engine.
-   Redis and Celery handle asynchronous processing.
-   The frontend uses Next.js, React, and TypeScript.
-   LLM providers are accessed through a provider-independent adapter.
-   Docker Compose supports local development.

### 7.3 Dependencies

-   Authentication provider and its availability.
-   LLM provider API, model limits, pricing, and regional availability.
-   Object storage and secrets-management provider.
-   Source database network access and permissions.
-   Connector library compatibility.
-   Database and object-storage backup services.
-   Email provider if invitations and notifications are enabled.
-   CI/CD and deployment infrastructure.

### 7.4 Open decisions

These require confirmation before production implementation:

-   Final product name and domain.
-   Initial hosting provider and region.
-   Authentication provider and pricing suitability.
-   Maximum file size and dataset size for MVP.
-   Supported Excel formats and workbook limits.
-   Whether MySQL and MongoDB must be fully functional in the first
    public demo.
-   Exact synchronization schedules and freshness promises.
-   LLM provider and model selection based on evaluation and cost.
-   Retention and deletion policy.
-   Whether customer-managed/private-network connectors are required in
    MVP.
