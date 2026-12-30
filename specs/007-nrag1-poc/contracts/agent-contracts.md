# LangGraph Agent Contracts

## Node input/output

Every node accepts `AgentState` plus typed dependencies and returns a narrow validated
`StatePatch`. Nodes cannot change owner/workspace/conversation/original question and never
return raw next-node names.

## Required nodes

`query_classifier`, `memory_retriever`, `query_planner`, `query_rewriter`,
`hyde_generator`, `hybrid_retriever`, `graph_retriever`, `result_fusion`,
`parent_expander`, `reranker`, `document_grader`, `answer_generator`,
`groundedness_grader`, `citation_validator`, `final_response`.

## Routers

```text
route_hyde(plan) -> use | skip
route_graph(plan) -> use | skip
route_document_grade(state) -> answer | rewrite_retry | insufficient_evidence
route_groundedness(state) -> cite | regenerate_once | insufficient_evidence
route_citations(state) -> answer | regenerate_once | insufficient_evidence
```

Only validated enum decisions select fixed edges.

## Retry invariants

- Original question is immutable.
- `retry_count` is monotonic 0-2.
- `query_rewriter` is unreachable at 2.
- Repeated/no-op rewritten queries terminate.
- `answer_retry_count` is monotonic 0-1 and cannot trigger new retrieval.
- LangGraph recursion limit is below any unsafe route budget.

## Evidence and citation

Answer generation receives selected `EvidenceChunk` items and separately labeled memory.
It emits structured claims with proposed evidence/citation IDs. Grounding grades every claim
against exact selected evidence. Citation validation resolves active owner-authorized source
chunks and claim support.

HyDE, rewrite, memory, graph path/relation, and answer draft types are rejected by citation and
evidence serializers.

## Checkpoint/traces

Checkpoint fields are bounded and contain IDs/references, plan, grades, counters, and safe
trace data. Raw HyDE, memory, source, rewrite, and answer drafts are not durably checkpointed.
Each node records duration, provider/model, decision code, retry, usage, and retrieval trace IDs.
