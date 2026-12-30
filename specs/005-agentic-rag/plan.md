# Implementation Plan: Self-Corrective Agentic RAG

**Branch**: `005-agentic-rag` | **Date**: 2026-12-28 | **Spec**: [spec.md](./spec.md)

## Summary

Implement LangGraph orchestration around the existing memory, hybrid retrieval, graph
retrieval, and evidence contracts. A Pydantic-validated typed state carries immutable identity
and original-question fields plus explicit retrieval, generation, grading, citation, retry,
and trace fields. Nodes perform one bounded responsibility each and return typed state
patches; conditional routing alone decides optional HyDE/graph use, retrieval retry, answer
regeneration, abstention, and completion.

The workflow permits at most two retrieval-refinement retries beyond the initial attempt.
Groundedness failure permits at most one answer regeneration without new retrieval; repeated
failure terminates in an insufficient-evidence response. No hypothetical passage, rewritten
query, memory record, or graph relation can become a citation. Final answer delivery is
blocked until claim/citation support, active publication, and tenant authorization are
revalidated.

## Technical Context

**Language/Version**: Python 3.12+

**Primary Dependencies**: LangGraph, Pydantic 2.x, LangChain-compatible model interfaces,
FastAPI, Feature 001 authentication/memory/audit contracts, Feature 003 retrieval/fusion/
reranking contracts, Feature 004 graph retrieval candidate contract, pytest

**Storage**: PostgreSQL for durable agent run summary, safe trace metadata, and evaluation
results; existing tenant-scoped conversation/memory stores; transient state/checkpointing uses
the configured LangGraph checkpoint store or request-local memory without broad document copies

**Testing**: pytest node unit tests; graph topology/routing tests; mocked provider/adapter
contracts; integration tests with retrieval and graph fixtures; end-to-end groundedness,
citation, loop, retry, and tenant-isolation suites

**Target Platform**: Container-friendly Linux API process; browser and streaming consumers use
the typed agent response/progress contract

**Project Type**: Modular backend orchestration service composed with existing retrieval,
memory, graph, and platform modules

**Performance Goals**: 95% of interactive answerable queries complete within 8 seconds under
the documented standard workload; bounded node/provider timeouts and at most two retrieval
refinement retries

**Constraints**: Immutable original question; typed conditional transitions; no infinite loops;
HyDE/rewrites are signal-only; memory is not enterprise evidence; graph retrieval never
bypasses ACL or source citation; all citations resolve to active authorized chunks; abstain on
weak support

**Scale/Scope**: Single-turn and conversation-context question orchestration, safe retrieval
refinement, grounded answer generation, citation/groundedness validation, and traces; excludes
arbitrary tool execution and long-running autonomous actions

## Constitution Check

*GATE: Passed before Phase 0; re-evaluated after Phase 1.*

| Constitution requirement | Compliance |
|---|---|
| Modular architecture | LangGraph nodes delegate to existing memory, retrieval, graph, reranker, model, and authorization services; route handlers only start/stream runs. |
| Enterprise security | Trusted user/tenant/conversation context is immutable. Every memory/retrieval call applies tenant and document permissions; final delivery revalidates citations. |
| Agent reliability | Explicit typed state, named nodes, typed transition outcomes, bounded recursion, two retrieval retries, one generation retry, and abstention are enforced outside model control. |
| Evidence boundary | Selected source chunks are the only citable evidence. HyDE, rewrites, memory, graph relations, and generated answer text cannot enter citation resolution. |
| Retrieval integrity | Features 003-004 provide filtered, fused, parent-expanded, reranked, provenance-preserving candidates. |
| Insufficient evidence | Weak relevance after retry budget or failed grounding/citation validation ends in a clear insufficient-evidence response. |
| Testing | Node, route, retry, loop, provider-failure, grounding, citation, memory, and tenant-isolation tests are required. |
| Observability | Every node records safe timings, decisions, providers, retry state, token usage, and retrieval provenance without raw sensitive content. |
| Delivery scope | No arbitrary tool, Cypher, code, external action, or unconstrained model routing is included. |

No justified violations are required.

## Project Structure

### Documentation (this feature)

```text
specs/005-agentic-rag/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
└── contracts/
    ├── api-contract.md
    └── agent-contracts.md
```

### Source Code (repository root)

```text
apps/backend/src/nexus/agent/
├── api/
├── config.py
├── graph/
│   ├── builder.py
│   ├── state.py
│   ├── routing.py
│   └── limits.py
├── nodes/
│   ├── query_classifier.py
│   ├── memory_retriever.py
│   ├── query_planner.py
│   ├── query_rewriter.py
│   ├── hyde_generator.py
│   ├── hybrid_retriever.py
│   ├── graph_retriever.py
│   ├── result_fusion.py
│   ├── parent_expander.py
│   ├── reranker.py
│   ├── document_grader.py
│   ├── answer_generator.py
│   ├── groundedness_grader.py
│   ├── citation_validator.py
│   └── final_response.py
├── schemas/
│   ├── state.py
│   ├── plan.py
│   ├── grades.py
│   ├── citations.py
│   └── trace.py
├── ports/
│   ├── model_provider.py
│   ├── memory_provider.py
│   └── retrieval_provider.py
├── services/
│   ├── runner.py
│   ├── idempotency.py
│   └── response.py
└── evaluation/
    ├── runner.py
    └── metrics.py

apps/backend/tests/agent/
├── unit/
│   ├── test_nodes.py
│   ├── test_routing.py
│   ├── test_retry_limits.py
│   ├── test_groundedness.py
│   └── test_citations.py
├── integration/
├── security/
└── regression/
```

**Structure Decision**: The agent module owns orchestration, state, routing, and validation but
does not duplicate memory, retrieval, graph, model, or citation-source implementations.
Provider contracts allow node isolation and deterministic route tests without loading external
systems.

## LangGraph State and Nodes

Required state fields:

```text
user_id
tenant_id
conversation_id
original_question
rewritten_queries
query_type
retrieval_plan
memory_context
retrieved_documents
graph_context
fused_documents
reranked_documents
selected_context
generated_answer
citation_references
retry_count
groundedness_score
final_status
```

Additional typed fields hold `active_query`, `hyde_text`, `document_grade`, `citation_grade`,
`generation_retry_count`, `trace`, `run_id`, `idempotency_key`, `workflow_version`, and safe
error state. Immutable `user_id`, `tenant_id`, `conversation_id`, and `original_question` are
validated at graph entry and cannot be changed by nodes.

Nodes:

1. `query_classifier`
2. `memory_retriever`
3. `query_planner`
4. `query_rewriter`
5. `hyde_generator`
6. `hybrid_retriever`
7. `graph_retriever`
8. `result_fusion`
9. `parent_expander`
10. `reranker`
11. `document_grader`
12. `answer_generator`
13. `groundedness_grader`
14. `citation_validator`
15. `final_response`

## Graph Topology and Conditional Routing

```text
START
  -> query_classifier
  -> memory_retriever
  -> query_planner
  -> [query_rewriter when plan requires; else after-plan]
  -> [hyde_generator when plan uses HyDE; else retrieval]
  -> hybrid_retriever
  -> [graph_retriever when plan uses graph; else result_fusion]
  -> result_fusion
  -> parent_expander
  -> reranker
  -> document_grader
       -> answer_generator if relevance sufficient
       -> query_rewriter if insufficient and retry_count < 2
       -> final_response(insufficient_evidence) otherwise
  -> groundedness_grader
       -> citation_validator if grounded
       -> answer_generator if answer generation retry unused and correction is safe
       -> final_response(insufficient_evidence) otherwise
  -> citation_validator
       -> final_response(answer) if all citations valid
       -> answer_generator if generation retry unused and correction is safe
       -> final_response(insufficient_evidence) otherwise
```

The rewriter returns to a bounded retrieval branch through `query_planner` or directly to the
strategy entry as configured; it cannot reset `retry_count` or alter the original question.
HyDE and graph decisions are validated route booleans, not model-selected node names.

## Retry and Terminal Guarantees

- Retrieval refinement retry count starts at 0 and increments before each rewrite/retry.
- Routes to retrieval retry are permitted only while `retry_count < 2`. The initial run plus
  at most two refinements produces no more than three retrieval attempts.
- Answer regeneration is independent and limited to one attempt when only the answer/citation
  assembly is repairable without new retrieval.
- A no-op rewrite, equivalent plan, repeated query fingerprint, unknown route, or invalid node
  state terminates safely.
- LangGraph recursion limit is set below the maximum valid topological path plus explicit
  buffers and is not user/model configurable.
- `final_response` is the only terminal node. It emits `answered`, `insufficient_evidence`,
  `cancelled`, or `failed_safe`.

## Grounding and Citation Safety

`answer_generator` receives selected source chunks, source references, and limited relevant
memory. It returns structured claim-citation mappings instead of free-form citation text alone.
`groundedness_grader` checks each claim against the exact selected chunk set and marks
unsupported claims. `citation_validator` verifies each reference exists in the run evidence,
has active publication and permission, resolves to the cited source chunk, and supports the
associated claim.

Memory, HyDE text, rewritten queries, graph path labels, and generated relationship statements
are represented in non-evidence state fields and are rejected by citation validation. If a
source is deleted/revoked after retrieval, final validation removes the claim or abstains.

## Provider and State Design

Classification, rewriting, HyDE, answer generation, groundedness grading, and document grading
use typed provider interfaces. Providers return Pydantic schemas; unexpected values become safe
node errors, never executable state or route names. Existing Feature 003 retrieval and Feature
004 graph services are called through typed adapters, preserving their trusted permission and
provenance models.

LangGraph checkpoint data stores only bounded, redacted state needed for continuation. Long
source bodies and generated hypothetical text are excluded from durable checkpoints or
encrypted/expired according to platform policy.

## Tracing and Evaluation

Each node records start/end, duration, input/output fingerprints, decision code, provider/model
identity, token usage, retry/attempt, safe error, and retrieval trace references. Raw question,
memory, source, HyDE, rewrite, generated answer, and provider errors are excluded from routine
traces.

Evaluation records compare workflow version, query classification, routing, recall/evidence
quality, groundedness, citation validity, insufficient-evidence behavior, retry count, latency,
tokens, and cost. A versioned regression suite covers all conditional branches.

## Phase 0 Research

See [research.md](./research.md) for decisions on typed state, LangGraph conditional routing,
checkpointing, retry budgets, answer regeneration, grounding/citation output, memory boundary,
provider interfaces, and safe tracing. All planning decisions are resolved.

## Phase 1 Design

- Typed graph state, node outputs, and terminal states: [data-model.md](./data-model.md)
- Agent run and stream HTTP contract: [contracts/api-contract.md](./contracts/api-contract.md)
- LangGraph node/provider/routing contracts:
  [contracts/agent-contracts.md](./contracts/agent-contracts.md)
- Validation procedure: [quickstart.md](./quickstart.md)

### Post-design Constitution Check

The design passes all gates. State identity and original question are immutable, every
conditional route is explicit, retrieval refines at most twice, generated content cannot
bypass grounding or source citation, HyDE/memory/graph assertions are segregated from
evidence, final authorization is revalidated, and traces are redacted. No arbitrary tool or
unbounded loop is introduced.

## Complexity Tracking

No constitution violations or exception justifications are required.
