from services.openalex_client import (
    fetch_topic_publications,
    fetch_author_publications
)
from services.pubmed_client import fetch_pubmed_ids


def retrieval_agent(state: dict) -> dict:
    task = state.get("task")
    topic = state.get("topic")
    author = state.get("author")
    events = state.get("events", [])

    state["retrieved_data"] = {}
    state["retrieval_warning"] = None
    status = "completed"
    details = {}

    if task == "publication_trend" and topic:
        openalex_data = fetch_topic_publications(topic)
        pubmed_ids = fetch_pubmed_ids(topic)

        if isinstance(openalex_data, dict) and openalex_data.get("error"):
            state["retrieval_warning"] = f"OpenAlex topic fetch failed: {openalex_data.get('reason')}"
            status = "error"
            details = {"reason": openalex_data.get("reason"), "source": "openalex_topic"}
        else:
            state["retrieved_data"] = {
                "openalex": openalex_data,
                "pubmed": pubmed_ids   # may contain error, that’s OK
            }

    elif task == "author_analysis" and author:
        openalex_data = fetch_author_publications(author)
        if isinstance(openalex_data, dict) and openalex_data.get("error"):
            state["retrieval_warning"] = f"OpenAlex author fetch failed: {openalex_data.get('reason')}"
            status = "error"
            details = {"reason": openalex_data.get("reason"), "source": "openalex_author"}
        else:
            state["retrieved_data"] = {
                "openalex": openalex_data
            }
    elif task == "publication_trend" and not topic:
        state["retrieval_warning"] = "Need a topic to analyze publication trends."
        status = "blocked"
        details = {"reason": "missing_topic"}
    elif task == "author_analysis" and not author:
        state["retrieval_warning"] = "Need an author name for author analysis."
        status = "blocked"
        details = {"reason": "missing_author"}
    else:
        state["retrieval_warning"] = "No retrieval pathway matched this task."
        status = "skipped"
        details = {"reason": "no_matching_task"}

    state["last_action"] = "data_retrieved"
    if not details:
        details = {
            "source_counts": {
                k: len(v) if isinstance(v, list) else 1 for k, v in state["retrieved_data"].items()
            }
        }
    events.append({
        "agent": "retrieval",
        "status": status,
        "details": details
    })
    state["events"] = events
    return state
