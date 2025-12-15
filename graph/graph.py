from langgraph.graph import END, StateGraph

from graph.state import RIAState
from graph.nodes import (
    analysis_node,
    explanation_node,
    followup_node,
    intent_node,
    retrieval_node,
)


def build_ria_graph():
    """Compile the RIA LangGraph pipeline."""
    graph = StateGraph(RIAState)

    graph.add_node("intent", intent_node)
    graph.add_node("retrieval", retrieval_node)
    graph.add_node("analysis", analysis_node)
    graph.add_node("explanation", explanation_node)
    graph.add_node("followup", followup_node)

    graph.set_entry_point("intent")
    graph.add_edge("intent", "retrieval")
    graph.add_edge("retrieval", "analysis")
    graph.add_edge("analysis", "explanation")
    graph.add_edge("explanation", "followup")

    graph.add_edge("followup", END)

    return graph.compile()

