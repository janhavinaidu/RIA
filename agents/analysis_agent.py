from collections import defaultdict
from statistics import mean

def analyze_publication_trend(openalex_data):
    year_counts = defaultdict(int)

    for work in openalex_data:
        year = work.get("publication_year")
        if year:
            year_counts[year] += 1

    sorted_years = dict(sorted(year_counts.items()))

    years = list(sorted_years.keys())
    counts = list(sorted_years.values())

    insight = "Insufficient data for trend analysis."

    if len(counts) >= 3:
        early_avg = mean(counts[:len(counts)//2])
        late_avg = mean(counts[len(counts)//2:])

        if late_avg > early_avg * 1.3:
            insight = "A clear growth acceleration is observed in recent years."
        elif late_avg > early_avg:
            insight = "A steady upward trend in publications is observed."
        else:
            insight = "Publication activity appears stable or declining."

    return {
        "year_wise_counts": sorted_years,
        "trend_insight": insight
    }


def analyze_author_profile(openalex_data):
    publication_years = []
    venues = defaultdict(int)

    for work in openalex_data:
        year = work.get("publication_year")
        if year:
            publication_years.append(year)

        venue = work.get("host_venue", {}).get("display_name")
        if venue:
            venues[venue] += 1

    if not publication_years:
        return {"insight": "No sufficient author data found."}

    first_year = min(publication_years)
    last_year = max(publication_years)

    insight = (
        f"The author has been actively publishing from {first_year} to {last_year}, "
        f"indicating sustained research involvement."
    )

    return {
        "total_publications": len(publication_years),
        "active_years": (first_year, last_year),
        "top_venues": dict(sorted(venues.items(), key=lambda x: x[1], reverse=True)[:5]),
        "author_insight": insight
    }


def analytical_reasoning_agent(state: dict) -> dict:
    task = state["task"]
    retrieved_data = state.get("retrieved_data", {})
    events = state.get("events", [])

    if task == "publication_trend":
        openalex_data = retrieved_data.get("openalex", [])
        analysis = analyze_publication_trend(openalex_data)
        state["interpreted_result"] = analysis

    elif task == "author_analysis":
        openalex_data = retrieved_data.get("openalex", [])
        analysis = analyze_author_profile(openalex_data)
        state["interpreted_result"] = analysis

    state["last_action"] = "analysis_completed"
    events.append({
        "agent": "analysis",
        "status": "completed",
        "details": {"task": task}
    })
    state["events"] = events
    return state
