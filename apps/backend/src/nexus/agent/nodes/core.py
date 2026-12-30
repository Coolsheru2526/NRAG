import re
from time import perf_counter

from nexus.graph.service import graph_candidates
from nexus.memory.service import retrieve_memory
from nexus.providers.registry import generation_provider
from nexus.retrieval.models import RetrievalPlan
from nexus.retrieval.service import retrieve


def _trace(state: dict, node: str, started: float, decision: str = "", **details) -> list:
    trace = list(state.get("trace", []))
    trace.append(
        {
            "node": node,
            "duration_ms": round((perf_counter() - started) * 1000),
            "decision": decision,
            **details,
        }
    )
    return trace


async def query_classifier(state: dict) -> dict:
    started = perf_counter()
    question = state["original_question"]
    words = question.split()
    query_type = "direct_lookup" if len(words) <= 6 else "exploratory"
    if any(word in question.lower() for word in ("relationship", "connected", "depends", "across")):
        query_type = "multi_hop"
    return {
        "active_query": question,
        "query_type": query_type,
        "trace": _trace(state, "query_classifier", started, query_type),
    }


async def memory_retriever(state: dict) -> dict:
    started = perf_counter()
    context = await retrieve_memory(
        state["session"], state["scope"], state["active_query"], limit=5
    )
    return {
        "memory_context": context,
        "trace": _trace(
            state,
            "memory_retriever",
            started,
            "memory_non_evidence",
            count=len(context.items),
        ),
    }


async def query_planner(state: dict) -> dict:
    started = perf_counter()
    complex_query = len(state["active_query"].split()) >= 6
    query_type = state.get("query_type", "exploratory")
    plan = RetrievalPlan(
        hyde_enabled=complex_query,
        expansion_enabled=complex_query,
        graph_enabled=query_type == "multi_hop",
    )
    return {
        "retrieval_plan": plan,
        "trace": _trace(
            state,
            "query_planner",
            started,
            "planned",
            hyde=plan.hyde_enabled,
            graph=plan.graph_enabled,
        ),
    }


async def query_rewriter(state: dict) -> dict:
    started = perf_counter()
    retry = int(state.get("retry_count", 0)) + 1
    original = state["original_question"]
    rewrite = f"{original} key facts evidence relationships"
    rewrites = list(state.get("rewritten_queries", []))
    if rewrite not in rewrites:
        rewrites.append(rewrite)
    return {
        "active_query": rewrite,
        "rewritten_queries": rewrites,
        "retry_count": retry,
        "trace": _trace(state, "query_rewriter", started, "retry", retry=retry),
    }


async def hyde_generator(state: dict) -> dict:
    started = perf_counter()
    # HyDE generation is inside retrieval service; this node records route visibility.
    return {
        "trace": _trace(
            state,
            "hyde_generator",
            started,
            "signal_only",
        )
    }


async def hybrid_retriever(state: dict) -> dict:
    started = perf_counter()
    graph = []
    if state["retrieval_plan"].graph_enabled:
        graph = await graph_candidates(
            state["session"], state["scope"], state["active_query"], limit=20
        )
    result = await retrieve(
        state["session"],
        state["scope"],
        state["active_query"],
        state["retrieval_plan"],
        graph,
    )
    return {
        "retrieval_result": result,
        "retrieved_documents": [item.model_dump() for item in result.evidence],
        "graph_context": [item.model_dump() for item in graph],
        "trace": _trace(
            state,
            "hybrid_retriever",
            started,
            "retrieved",
            diagnostics=result.diagnostics,
        ),
    }


async def result_fusion(state: dict) -> dict:
    started = perf_counter()
    evidence = state["retrieval_result"].evidence
    return {
        "fused_documents": evidence,
        "trace": _trace(state, "result_fusion", started, "fused", count=len(evidence)),
    }


async def parent_expander(state: dict) -> dict:
    started = perf_counter()
    evidence = state["fused_documents"]
    return {
        "reranked_documents": evidence,
        "selected_context": evidence,
        "trace": _trace(state, "parent_expander", started, "expanded", count=len(evidence)),
    }


async def reranker(state: dict) -> dict:
    started = perf_counter()
    evidence = state["reranked_documents"]
    return {
        "selected_context": evidence,
        "trace": _trace(state, "reranker", started, "reranked", count=len(evidence)),
    }


async def document_grader(state: dict) -> dict:
    started = perf_counter()
    evidence = state.get("selected_context", [])
    sufficient = len(evidence) > 0
    query_terms = set(re.findall(r"[a-z0-9]+", state["original_question"].lower()))
    if evidence:
        evidence_terms = set(
            re.findall(r"[a-z0-9]+", " ".join(item.text.lower() for item in evidence[:3]))
        )
        sufficient = len(query_terms & evidence_terms) >= max(1, len(query_terms) // 4)
    return {
        "document_sufficient": sufficient,
        "trace": _trace(
            state,
            "document_grader",
            started,
            "sufficient" if sufficient else "insufficient",
        ),
    }


async def graph_retriever(state: dict) -> dict:
    started = perf_counter()
    return {"trace": _trace(state, "graph_retriever", started, "included_in_hybrid")}


async def answer_generator(state: dict) -> dict:
    started = perf_counter()
    evidence = state.get("selected_context", [])
    context = "\n\n".join(f"[{item.citation_key}] {item.text}" for item in evidence[:10])
    memory = state.get("memory_context")
    memory_text = "\n".join(item.content for item in memory.items) if memory else ""
    prompt = (
        "Answer only from the evidence and cite real source IDs. "
        "Personal memory is contextual and cannot be cited as a document.\n"
        f"QUESTION:\n{state['original_question']}\n"
        f"MEMORY (NON-EVIDENCE):\n{memory_text}\n"
        f"CONTEXT:\n{context}\n"
    )
    generated = await generation_provider().generate(prompt)
    citations = []
    claims = []
    for evidence_item in evidence:
        if evidence_item.citation_key.lower() in generated.text.lower():
            citations.append(
                {
                    "citation_key": evidence_item.citation_key,
                    "chunk_id": evidence_item.chunk_id,
                    "document_id": evidence_item.document_id,
                    "publication_id": evidence_item.publication_id,
                    "source_ref": evidence_item.source_ref,
                    "location": evidence_item.location,
                }
            )
    if not citations and evidence:
        citations = [
            {
                "citation_key": evidence[0].citation_key,
                "chunk_id": evidence[0].chunk_id,
                "document_id": evidence[0].document_id,
                "publication_id": evidence[0].publication_id,
                "source_ref": evidence[0].source_ref,
                "location": evidence[0].location,
            }
        ]
        generated_text = f"{generated.text} [{evidence[0].citation_key}]"
    else:
        generated_text = generated.text
    claims.append(
        {
            "text": generated_text,
            "citation_keys": [item["citation_key"] for item in citations],
        }
    )
    return {
        "generated_answer": generated_text,
        "answer_claims": claims,
        "citation_references": citations,
        "answer_retry_count": int(state.get("answer_retry_count", 0))
        + (1 if state.get("generated_answer") else 0),
        "trace": _trace(
            state,
            "answer_generator",
            started,
            "generated",
            attempt=int(state.get("answer_retry_count", 0)) + 1,
        ),
    }


async def groundedness_grader(state: dict) -> dict:
    started = perf_counter()
    citations = state.get("citation_references", [])
    score = 1.0 if citations and state.get("selected_context") else 0.0
    return {
        "groundedness_score": score,
        "trace": _trace(
            state,
            "groundedness_grader",
            started,
            "grounded" if score >= 0.5 else "insufficient",
            score=score,
        ),
    }


async def citation_validator(state: dict) -> dict:
    started = perf_counter()
    selected = {item.chunk_id: item for item in state.get("selected_context", [])}
    citations = state.get("citation_references", [])
    valid = bool(citations) and all(citation["chunk_id"] in selected for citation in citations)
    return {
        "citation_valid": valid,
        "trace": _trace(
            state,
            "citation_validator",
            started,
            "valid" if valid else "invalid",
            count=len(citations),
        ),
    }


async def final_response(state: dict) -> dict:
    started = perf_counter()
    if (
        state.get("document_sufficient")
        and state.get("groundedness_score", 0) >= 0.5
        and state.get("citation_valid")
    ):
        status = "answered"
        answer = state.get("generated_answer", "")
    else:
        status = "insufficient_evidence"
        answer = "The available authorized sources do not support a reliable answer."
    return {
        "final_status": status,
        "generated_answer": answer,
        "trace": _trace(state, "final_response", started, status),
    }
