from langgraph.graph import END, StateGraph

from nexus.agent import nodes
from nexus.agent.state import AgentState
from nexus.platform.config import get_settings


def _after_grade(state: AgentState) -> str:
    if state.get("document_sufficient"):
        return "generate"
    if int(state.get("retry_count", 0)) < get_settings().max_retrieval_retries:
        return "rewrite"
    return "insufficient"


def _after_grounding(state: AgentState) -> str:
    if float(state.get("groundedness_score", 0)) >= 0.5:
        return "validate"
    if int(state.get("answer_retry_count", 0)) < get_settings().max_answer_retries:
        return "regenerate"
    return "insufficient"


def _after_citations(state: AgentState) -> str:
    if state.get("citation_valid"):
        return "answer"
    if int(state.get("answer_retry_count", 0)) < get_settings().max_answer_retries:
        return "regenerate"
    return "insufficient"


def _hyde_route(state: AgentState) -> str:
    return "hyde" if state["retrieval_plan"].hyde_enabled else "retrieve"


def build_graph():
    builder = StateGraph(AgentState)
    builder.add_node("query_classifier", nodes.query_classifier)
    builder.add_node("memory_retriever", nodes.memory_retriever)
    builder.add_node("query_planner", nodes.query_planner)
    builder.add_node("query_rewriter", nodes.query_rewriter)
    builder.add_node("hyde_generator", nodes.hyde_generator)
    builder.add_node("hybrid_retriever", nodes.hybrid_retriever)
    builder.add_node("graph_retriever", nodes.graph_retriever)
    builder.add_node("result_fusion", nodes.result_fusion)
    builder.add_node("parent_expander", nodes.parent_expander)
    builder.add_node("reranker", nodes.reranker)
    builder.add_node("document_grader", nodes.document_grader)
    builder.add_node("answer_generator", nodes.answer_generator)
    builder.add_node("groundedness_grader", nodes.groundedness_grader)
    builder.add_node("citation_validator", nodes.citation_validator)
    builder.add_node("final_response", nodes.final_response)

    builder.set_entry_point("query_classifier")
    builder.add_edge("query_classifier", "memory_retriever")
    builder.add_edge("memory_retriever", "query_planner")
    builder.add_conditional_edges(
        "query_planner", _hyde_route, {"hyde": "hyde_generator", "retrieve": "hybrid_retriever"}
    )
    builder.add_edge("hyde_generator", "hybrid_retriever")
    builder.add_edge("hybrid_retriever", "graph_retriever")
    builder.add_edge("graph_retriever", "result_fusion")
    builder.add_edge("result_fusion", "parent_expander")
    builder.add_edge("parent_expander", "reranker")
    builder.add_edge("reranker", "document_grader")
    builder.add_conditional_edges(
        "document_grader",
        _after_grade,
        {
            "generate": "answer_generator",
            "rewrite": "query_rewriter",
            "insufficient": "final_response",
        },
    )
    builder.add_edge("query_rewriter", "hybrid_retriever")
    builder.add_conditional_edges(
        "answer_generator",
        lambda _: "ground",
        {"ground": "groundedness_grader"},
    )
    builder.add_conditional_edges(
        "groundedness_grader",
        _after_grounding,
        {
            "validate": "citation_validator",
            "regenerate": "answer_generator",
            "insufficient": "final_response",
        },
    )
    builder.add_conditional_edges(
        "citation_validator",
        _after_citations,
        {
            "answer": "final_response",
            "regenerate": "answer_generator",
            "insufficient": "final_response",
        },
    )
    builder.add_edge("final_response", END)
    return builder.compile()
