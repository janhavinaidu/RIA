import re
from typing import Optional


def _extract_author_name(user_query: str) -> Optional[str]:
    """Heuristic to grab author names from various phrasings."""
    direct = re.search(
        r"(?:author|researcher|scientist|papers?\s+by|works?\s+by|publications?\s+by)\s+([A-Za-z][A-Za-z\s\-]+)",
        user_query,
        re.IGNORECASE,
    )
    if direct:
        return direct.group(1).strip()

    by_phrase = re.search(r"\bby\s+([A-Z][a-z]+(?:\s[A-Z][a-z]+){0,3})", user_query)
    if by_phrase:
        return by_phrase.group(1).strip()

    candidates = re.findall(r"\b[A-Z][a-z]+(?:\s[A-Z][a-z]+){1,3}\b", user_query)
    if candidates:
        return max(candidates, key=len)
    return None


def intent_classification_agent(user_query: str, state: dict) -> dict:
    query_lower = user_query.lower()
    existing_task = state.get("task")
    events = state.get("events", [])

    # --- Identify task ---
    if existing_task:
        task = existing_task
    else:
        if "trend" in query_lower or "growth" in query_lower:
            task = "publication_trend"
        elif "institution" in query_lower:
            task = "institution_analysis"
        elif any(
            kw in query_lower
            for kw in ["author", "researcher", "profile", "papers by", "works by", "publications by", "bio"]
        ):
            task = "author_analysis"
        elif "by " in query_lower:
            task = "author_analysis"
        else:
            task = "publication_trend"

    # --- Extract topic ---
    topic_match = re.search(r"(?:on|about|for)\s([a-zA-Z\s]+)", query_lower)
    topic = topic_match.group(1).strip() if topic_match else state.get("topic")

    # --- Extract author name ---
    author = state.get("author")
    if task == "author_analysis" or not author:
        author = _extract_author_name(user_query) or author

    state.update({
        "user_query": user_query,
        "topic": topic,
        "task": task,
        "author": author,
        "last_action": "intent_classified"
    })
    events.append({
        "agent": "intent",
        "status": "completed",
        "details": {"topic": topic, "task": task, "author": author}
    })
    state["events"] = events

    return state
