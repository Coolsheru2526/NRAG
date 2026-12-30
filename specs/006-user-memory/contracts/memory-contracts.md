# Memory Internal Contracts

## Trusted scope

```text
MemoryScope(tenant_id, user_id, conversation_id?)
```

All ports require `MemoryScope`; implementations reject missing, mismatched, revoked, or
unauthorized scope. Browser IDs may select an authorized tenant/conversation but cannot create
scope or broaden it.

## Checkpoint and Store adapter

```text
load(scope, thread_id, checkpoint_id?) -> bounded state
save(scope, thread_id, state, parent_checkpoint_id) -> checkpoint metadata
expire(scope, policy) -> deletion result
delete(scope, thread/conversation/all) -> deletion result
```

If LangGraph Store supports required namespace/search/lifecycle behavior, the adapter delegates;
otherwise PostgreSQL supplies the contract. Store entries are not treated as policy-authoritative
long-term memories.

## Candidate extraction

```text
evaluate(candidate, scope, consent, policy) -> EligibilityDecision
promote(decision, scope) -> StructuredMemoryWrite
```

Decision fields: allowed/rejected/review/conversation-only, category, stability, sensitivity,
reason code, source, confidence, policy/consent versions. The decision is produced before any
long-term or Qdrant write.

## Structured repository

Operations require scope and optimistic version:

- Create active memory from eligible source
- Get/list only own scope
- Correct/supersede
- Revoke/expire visibility
- Start/advance deletion

Every mutation audits safe operation metadata and emits an outbox event in the same PostgreSQL
transaction.

## Semantic index

```text
upsert(memory_snapshot, embedding, scope) -> deterministic point ID
search(query_embedding, filter, limit) -> semantic candidates
invalidate(memory_id/version, scope)
delete(scope, memory/conversation/all)
```

Mandatory Qdrant filter is a conjunction of tenant, user, active, consent policy, and expiry.
Search results are resolved against PostgreSQL before use.

## Relevance filtering

After tenant/user Qdrant filtering, candidates are bounded, deduplicated by memory/version,
minimum-relevance filtered, and sorted deterministically. Revalidation checks current consent,
policy, status, expiry, and authoritative content.

## Summary service

```text
summarize(scope, conversation_range, prior_summary) -> Summary
```

Output includes source range/hash, bounded text, model/version, dates, and expiry. A summary is
not promoted to long-term memory by this operation.

## RAG adapter

```text
retrieve_for_run(trusted_scope, query, limits) -> MemoryContext
```

MemoryContext contains short-term references/summary and relevant long-term items labeled
`non_evidence`. It does not expose document citation IDs or enter Feature 003 evidence fusion.

## Lifecycle contracts

Expiration and deletion set retrieval visibility off first. Per-layer jobs use deterministic
scope targets and idempotent delete operations. Complete state is possible only when all
required layers report success.
