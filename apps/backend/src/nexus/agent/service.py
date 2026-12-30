from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from nexus.agent.graph import build_graph
from nexus.auth.scope import OwnerScope
from nexus.memory.checkpoint import save_checkpoint


async def run_agent(
    session: AsyncSession,
    scope: OwnerScope,
    question: str,
    conversation_id: UUID | None = None,
) -> dict:
    if not question.strip() or len(question) > 4000:
        raise ValueError("invalid question")
    run_id = str(uuid4())
    state = {
        "run_id": run_id,
        "user_id": str(scope.user_id),
        "workspace_id": str(scope.workspace_id),
        "conversation_id": str(conversation_id or uuid4()),
        "original_question": question,
        "active_query": question,
        "rewritten_queries": [],
        "retry_count": 0,
        "answer_retry_count": 0,
        "groundedness_score": 0.0,
        "final_status": "running",
        "trace": [],
        "scope": scope,
        "session": session,
    }
    result = await build_graph().ainvoke(
        state, config={"recursion_limit": 32, "run_name": f"nrag1-{run_id}"}
    )
    await save_checkpoint(session, scope, result["conversation_id"], result)
    return {
        "run_id": run_id,
        "status": result["final_status"],
        "answer": result.get("generated_answer", ""),
        "citations": result.get("citation_references", []),
        "retry_count": result.get("retry_count", 0),
        "groundedness_score": result.get("groundedness_score", 0.0),
        "trace": result.get("trace", []),
    }
