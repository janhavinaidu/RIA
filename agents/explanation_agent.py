def format_publication_trend_explanation(analysis):
    year_counts = analysis.get("year_wise_counts", {})
    insight = analysis.get("trend_insight", "")

    if not year_counts:
        return "No sufficient publication data was available to generate an explanation."

    explanation = (
        "The publication trend analysis was performed by aggregating research papers "
        "on a year-wise basis. The number of publications for each year was counted "
        "using verified records.\n\n"
        "Year-wise publication distribution:\n"
    )

    for year, count in year_counts.items():
        explanation += f"- {year}: {count} publications\n"

    explanation += (
        "\nBased on the observed distribution, the system evaluated changes in "
        "publication volume over time. "
        f"{insight}"
    )

    return explanation


def format_author_analysis_explanation(analysis):
    total = analysis.get("total_publications")
    active_years = analysis.get("active_years")
    venues = analysis.get("top_venues", {})
    insight = analysis.get("author_insight", "")

    if not total:
        return "Insufficient data was available to analyze the author profile."

    explanation = (
        f"The author analysis examined a total of {total} publications attributed "
        "to the researcher.\n\n"
        f"Active publication period: {active_years[0]} to {active_years[1]}.\n\n"
    )

    if venues:
        explanation += "Top publication venues:\n"
        for venue, count in venues.items():
            explanation += f"- {venue}: {count} papers\n"

    explanation += f"\n{insight}"

    return explanation


def explanation_formatting_agent(state: dict) -> dict:
    task = state.get("task")
    analysis = state.get("interpreted_result")
    events = state.get("events", [])

    if task == "publication_trend":
        explanation = format_publication_trend_explanation(analysis)

    elif task == "author_analysis":
        explanation = format_author_analysis_explanation(analysis)

    else:
        explanation = "No explanation is available for the selected task."

    state["interpreted_result"] = {
        "analysis": analysis,
        "explanation": explanation
    }

    state["last_action"] = "explanation_generated"
    events.append({
        "agent": "explanation",
        "status": "completed",
        "details": {"task": task}
    })
    state["events"] = events
    return state
