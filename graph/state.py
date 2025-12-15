from typing import Any, Dict, List, Optional, TypedDict


class RIAState(TypedDict, total=False):
    """Shared state passed between LangGraph nodes."""

    user_query: str
    topic: Optional[str]
    task: Optional[str]
    author: Optional[str]
    retrieved_data: Dict[str, Any]
    interpreted_result: Dict[str, Any]
    last_action: Optional[str]
    suggested_options: List[str]

