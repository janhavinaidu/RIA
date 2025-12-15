from agents.analysis_agent import analytical_reasoning_agent
from agents.explanation_agent import explanation_formatting_agent
from agents.followup_agent import followup_planning_agent
from agents.intent_agent import intent_classification_agent
from agents.retrieval_agent import retrieval_agent


def intent_node(state: dict):
    return intent_classification_agent(state.get("user_query", ""), state)


def retrieval_node(state: dict):
    return retrieval_agent(state)


def analysis_node(state: dict):
    return analytical_reasoning_agent(state)


def explanation_node(state: dict):
    return explanation_formatting_agent(state)


def followup_node(state: dict):
    return followup_planning_agent(state)

