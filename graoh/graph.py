from langgraph.graph import StateGraph, END
from graph.state import RIAState
from graph.nodes import (
    intent_node,
    retrieval_node,
    analysis_node,
    explanation_node,
    followup_node
)

def build_ria_graph():
    graph = StateGraph(RIAState)

    # Register nodes
    graph.add_node("intent", intent_node)
    graph.add_node("retrieval", retrieval_node)
    graph.add_node("analysis", analysis_node)
    graph.add_node("explanation", explanation_node)
    graph.add_node("followup", followup_node)

    # Define flow
    graph.set_entry_point("intent")
    graph.add_edge("intent", "retrieval")
    graph.add_edge("retrieval", "analysis")
    graph.add_edge("analysis", "explanation")
    graph.add_edge("explanation", "followup")

    # Loop for iterative research
    graph.add_conditional_edges(
        "followup",
        lambda state: "intent" if state.get("last_action") == "followup_selected" else END
    )

    return graph.compile()
