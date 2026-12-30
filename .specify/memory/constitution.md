<!--
Sync Impact Report
- Version change: unratified scaffold → 1.0.0
- Modified principles: all template placeholders replaced with 12 NEXUS RAG principles
- Added sections: System Constraints, Delivery Workflow
- Removed sections: none
- Follow-up TODOs: none
-->

# NEXUS RAG Constitution

## Core Principles

### I. Modular Architecture

NEXUS RAG MUST separate API, ingestion, retrieval, graph, agent, memory, evaluation,
database, security, and frontend responsibilities. Modules MUST communicate through explicit,
versioned interfaces. Circular dependencies and monolithic service modules are prohibited.
Domain logic MUST remain outside route handlers and UI components.

**Rationale**: Clear boundaries make security controls, retrieval behavior, and multimodal
pipelines independently testable and evolvable.

### II. Enterprise Security

Tenant isolation MUST be enforced at every data access boundary. Authorization MUST use RBAC
and least privilege, and retrieval MUST apply document-level permissions. File type, size, and
content MUST be validated before processing. Secrets MUST come from environment or
configuration providers and MUST NOT be committed to source control. Sensitive actions MUST
be audited. SQL and Cypher MUST be parameterized, and arbitrary model-generated code or
queries MUST NOT be executed. Deletion workflows MUST remove source files, chunks, vectors,
graph entities and relations, and derived data.

**Rationale**: A RAG system expands the impact radius of data leakage, so authorization and
governed deletion are invariants rather than best-effort features.

### III. Reliable Multimodal Ingestion

Ingestion MUST preserve source provenance and structural metadata for text, tables, images,
charts, scanned documents, audio, and video. Pipelines MUST be idempotent and observable.
Partially processed document indexes MUST NOT be published. Page, slide, sheet, bounding-box,
and timestamp references MUST be preserved when available.

**Rationale**: Stable provenance and atomic publication are required for reproducible retrieval,
meaningful citations, and safe reprocessing.

### IV. Retrieval Quality

Retrieval MUST support dense and sparse search, hybrid fusion, metadata filtering, HyDE, query
expansion, parent-child retrieval, and reranking. Each method MUST be measurable and
independently configurable. Generated hypothetical documents MUST be retrieval aids only and
MUST NOT be treated as evidence. Source identifiers and permission filters MUST survive every
retrieval, fusion, expansion, and reranking stage.

**Rationale**: Independent controls and preserved evidence boundaries prevent optimization
from weakening traceability or security.

### V. Knowledge Graph Integrity

Entities and relationships MUST record provenance and the source chunks supporting each
extracted fact. Entity resolution and update or deletion behavior MUST be explicitly defined.
Graph edges MUST NOT be accepted as true without source evidence. Unconstrained LLM-generated
Cypher MUST NOT be allowed.

**Rationale**: A graph amplifies extracted relationships; unsupported or stale edges can
mislead every downstream retrieval and agent workflow.

### VI. Agent Workflow Reliability

Agent workflows MUST use explicit LangGraph state, nodes, and conditional transitions. Retries
and recursion MUST be bounded. Workflows MUST validate document relevance, groundedness, and
citations before producing a final response. They MUST return a clear insufficient-evidence
response when support is inadequate and MUST prevent endless query rewriting or retrieval
loops.

**Rationale**: Explicit control flow and evidence gates make agent behavior predictable,
auditable, and bounded in cost.

### VII. Memory Governance

Conversational memory MUST remain separate from enterprise document knowledge. Memory MUST be
scoped by user and tenant, with defined consent, retention, review, and deletion behavior. Every
message MUST NOT be persisted as long-term memory by default.

**Rationale**: Memory is personal and mutable, while enterprise knowledge is governed source
evidence; conflating them creates privacy and correctness risks.

### VIII. Testing and Evaluation

The project MUST maintain unit, integration, API, agent, end-to-end, security, and performance
tests plus a versioned evaluation dataset. Evaluation MUST track retrieval and answer quality,
latency, token usage, and cost. Authorization and tenant-isolation failures MUST block release.
RAGAS or other quality scores MUST NOT substitute for security correctness.

**Rationale**: Quality metrics cannot compensate for unauthorized access, and repeatable
evaluation is required to detect regressions across models and retrieval strategies.

### IX. Observability

Ingestion, retrieval, graph expansion, reranking, and generation MUST be traceable. Telemetry
MUST record latency, token usage, retries, model identifiers, and errors. Logs MUST NOT contain
secrets or unnecessary sensitive document content.

**Rationale**: End-to-end traces are necessary to diagnose quality, cost, and reliability
failures without creating a second sensitive data store.

### X. Maintainability

Python code MUST use type hints, Pydantic schemas, clear naming, focused modules, and
centralized configuration. Architectural decisions and environment setup MUST be documented.
Database changes MUST include migrations, and local development instructions MUST be
reproducible.

**Rationale**: Explicit contracts and repeatable setup reduce integration defects and make
evolving models, stores, and retrieval pipelines safer.

### XI. Frontend Quality

The frontend MUST use typed API contracts and accessible components. It MUST show ingestion
progress and meaningful source citations. Unauthorized documents, graph nodes, and memory
records MUST NOT be exposed by frontend routes, payloads, or presentation logic.

**Rationale**: The user interface must preserve backend authorization and make provenance
visible without leaking restricted data.

### XII. Delivery Discipline

Every feature MUST define acceptance criteria, tests, and documentation before completion.
Implementation MUST remain within the active feature's scope. Relevant checks MUST pass and
the diff MUST be reviewed before work is declared complete.

**Rationale**: Explicit completion gates prevent scope drift and keep governance enforceable
throughout incremental delivery.

## System Constraints

- Cross-module contracts MUST define authorization context, tenant identity, source identity,
  provenance, and error behavior.
- Retrieval and graph queries MUST preserve permission filters from request entry through
  response generation.
- Data lifecycle operations MUST account for source storage, chunks, vector indexes, graph
  data, caches, and derived artifacts.
- Dependencies, environment variables, model identifiers, and storage configuration MUST be
  explicit, centrally managed, and reproducible.

## Delivery Workflow

- Specifications and plans MUST identify affected modules, security boundaries, data
  migrations, observability, and acceptance criteria.
- Tests MUST be added or updated for behavior introduced or changed, including negative
  authorization and tenant-isolation cases where applicable.
- Releases MUST demonstrate passing relevant tests, completed migrations, traceable
  evaluation results, and documented operational requirements.
- Deviations from a principle MUST be documented with scope, justification, owner, and
  expiration; deviations MUST NOT silently become permanent exceptions.

## Governance

This constitution supersedes conflicting project practices. Amendments MUST be proposed as a
reviewable change that identifies the affected principles, compatibility impact, migration
needs, and effective date. Constitution changes follow semantic versioning: MAJOR for backward
incompatible principle removals or redefinitions, MINOR for new principles or materially
expanded governance, and PATCH for clarifications or non-semantic refinements.

Every specification, implementation plan, pull request, and release review MUST verify
compliance with applicable principles. Security, tenant isolation, provenance, evidence, and
deletion requirements MUST be treated as release gates where affected. Maintainers MUST review
the constitution when architecture, data stores, model providers, or governance obligations
materially change.

**Version**: 1.0.0 | **Ratified**: 2026-12-28 | **Last Amended**: 2026-12-28
