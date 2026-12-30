# Phase 0 Research: Self-Corrective Agentic RAG

## Explicit typed state

- **Decision**: Use a Pydantic-validated LangGraph state with immutable identity/original
  fields and reducers for append-only rewrites and trace events.
- **Rationale**: Nodes can be tested independently while invalid state cannot be selected as a
  route or serialized into evidence.
- **Alternatives considered**: A dictionary state is flexible but allows typo-based routing and
  accidental mutation. A fully immutable functional state is safer but cumbersome for traces.

## Conditional routing

- **Decision**: Nodes return typed domain decisions; routing functions map validated enums to
  fixed graph edges. Nodes and models never return node names or raw graph instructions.
- **Rationale**: Prevents model-directed arbitrary control flow.
- **Alternatives considered**: Let the classifier return next-node names, which permits drift
  and invalid transitions.

## Retry budget

- **Decision**: Permit two retrieval refinements beyond the initial attempt and one separate
  answer-generation retry, with explicit counters and no-op detection.
- **Rationale**: Meets the required correction capability without allowing endless loops or
  repeated query drift.
- **Alternatives considered**: Unlimited retries improve theoretical recall but violate
  bounded latency/cost guarantees. One total retry can prematurely fail hard queries.

## HyDE and graph routing

- **Decision**: Query planning selects bounded booleans for HyDE and graph retrieval using
  validated query-type/profile policies; failures fall back to original hybrid retrieval.
- **Rationale**: Optional capabilities remain measurable and do not become graph-path
  requirements for simple questions.
- **Alternatives considered**: Always-on HyDE/graph increases cost and noise.

## Memory boundary

- **Decision**: Short-term and eligible long-term memory are separate state collections
  passed to planning/answering. They cannot enter selected evidence or citation references.
- **Rationale**: Memory aids conversational continuity but is not authoritative enterprise
  evidence.
- **Alternatives considered**: Treating memory like retrieved evidence risks privacy leakage
  and unsupported factual citations.

## Grounding output

- **Decision**: Answer generation produces claims with candidate source citation IDs. The
  grounding grader evaluates claim-to-chunk support, and citation validation resolves IDs
  against the exact selected source set.
- **Rationale**: A structured mapping is more testable than parsing prose after generation.
- **Alternatives considered**: Answer-only generation with regex citations cannot reliably
  detect unsupported claim/citation pairs.

## Answer correction

- **Decision**: After grounding/citation failure, permit one answer-only regeneration. It may
  remove unsupported claims but cannot trigger new retrieval. Repeated failure abstains.
- **Rationale**: Avoids hiding retrieval insufficiency behind arbitrary generation retries.
- **Alternatives considered**: Re-entering retrieval after answer failure consumes the same
  retry budget ambiguously and increases loops.

## LangGraph checkpointing

- **Decision**: Checkpoint bounded identifiers, plans, selected source references, grades, and
  trace metadata. Exclude raw hypothetical text, memory bodies, full source bodies, answer
  drafts, and provider exception text from durable checkpoints.
- **Rationale**: Recovery remains possible without creating a parallel sensitive document store.
- **Alternatives considered**: Full-state persistence simplifies debugging but leaks content
  and increases retention risk.

## Safe observability

- **Decision**: Record node-level counts/timing/provider/version/decision codes and hashes or
  opaque references, not raw sensitive input/output.
- **Rationale**: Supports diagnosis and evaluation without duplicating enterprise or personal
  data into traces.
- **Alternatives considered**: Full prompts/responses violate the constitution's observability
  guidance.
