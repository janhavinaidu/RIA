def followup_planning_agent(state: dict) -> dict:
    task = state.get("task")
    suggestions = []
    events = state.get("events", [])

    if task == "publication_trend":
        suggestions = [
            "Explore top authors in this topic",
            "Analyze institution-wise contributions"
        ]

    elif task == "author_analysis":
        suggestions = [
            "View publication trend of this topic",
            "Explore institutions the author is affiliated with"
        ]

    elif task == "institution_analysis":
        suggestions = [
            "Explore top authors from this institution",
            "Analyze regional publication trends"
        ]

    else:
        suggestions = [
            "Perform topic-wise publication analysis",
            "Explore researcher contributions"
        ]

    state["suggested_options"] = suggestions
    state["last_action"] = "followups_generated"
    events.append({
        "agent": "followup",
        "status": "completed",
        "details": {"count": len(suggestions)}
    })
    state["events"] = events
    return state
