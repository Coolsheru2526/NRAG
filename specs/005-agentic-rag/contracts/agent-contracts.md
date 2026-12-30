# LangGraph Agent Contracts

## Node contract

Every node:

```text
async node(state: AgentState, runtime: NodeDependencies) -> StatePatch
```

`StatePatch` is a Pydantic model declaring exactly the fields the node may change. Nodes cannot
modify immutable identity/original-question fields and cannot return a next node name.

## Node responsibilities

| Node | Output |
|---|---|
| query_classifier | Validated query type and safe capability hints |
| memory_retriever | Authorized bounded short/long memory references |
| query_planner | Versioned retrieval plan and route decisions |
| query_rewriter | One bounded query refinement and incremented retry count |
| hyde_generator | Ephemeral hypothetical signal text/metadata |
| hybrid_retriever | Feature 003-permission-filtered candidates and trace |
| graph_retriever | Feature 004 source-resolved graph candidates and trace |
| result_fusion | Deduplicated candidate set |
| parent_expander | Authorized bounded parent context |
| reranker | Bounded reranked candidates |
| document_grader | Sufficient/insufficient relevance grade |
| answer_generator | Structured claim/citation candidate |
| groundedness_grader | Claim support grade |
| citation_validator | Real-source citation validation |
| final_response | Terminal typed response |

## Router contracts

Routers accept only validated state:

```text
should_use_hyde(plan) -> use_hyde | skip_hyde
should_use_graph(plan) -> use_graph | skip_graph
route_after_document_grade(state) -> answer | rewrite_retry | insufficient_evidence
route_after_groundedness(state) -> validate | regenerate_once | insufficient_evidence
route_after_citations(state) -> answer | regenerate_once | insufficient_evidence
```

No model output, user value, or provider response is translated directly into an edge name.

## Retry invariants

- `retry_count` is incremented by `query_rewriter`.
- `query_rewriter` is unreachable when `retry_count >= 2`.
- The rewritten query fingerprint must differ from original and prior rewrites.
- No node resets `retry_count`.
- `answer_retry_count` is independent, monotonic, and at most 1.
- LangGraph recursion/step limits enforce a stricter upper bound than the theoretical valid
  path.

## Evidence contract

Only `EvidenceChunk` values can enter `selected_context`, `AnswerCandidate.support`, and
`CitationReference.chunk_id`. Evidence has stable chunk, document, source, publication,
permission, and source-reference fields. HyDE, memory, rewrites, and graph path metadata have
separate types rejected by those serializers.

## Model provider contract

Classification, planning, rewrite, HyDE, answer, and grading providers return Pydantic output
schemas. Provider methods receive explicit timeouts/token/output limits and tenant-safe inputs.
Provider text cannot invoke tools, execute code/query, choose a graph node, or mutate state.

## Memory provider contract

Input requires trusted user, tenant, conversation, consent/retention policy, and relevance
limits. Output separates short-term and long-term references and never changes document
permission context.

## Retrieval provider contract

Feature 003 retrieval accepts the original/current/expanded queries plus mandatory trusted
permission context and returns candidates/traces. Feature 004 graph retrieval uses the same
permission model and returns source-resolved candidates, never edge text as evidence.

## Final response contract

`final_response` emits exactly one terminal type:

- Answer: safe grounded text, claim/citation mappings, source metadata
- Insufficient evidence: safe explanation and optional next permitted action
- Cancelled: bounded cancellation reason
- Failed safe: generic non-disclosing operational failure

It revalidates active publication and permission immediately before serialization.
