import altair as alt
import pandas as pd
import streamlit as st

from graph.graph import build_ria_graph
from state import initialize_state
from utils.helpers import (
    build_top_venues_df,
    build_year_trend_df,
    build_citations_trend_df,
    summarize_openalex_records,
)

graph_app = build_ria_graph()

st.set_page_config(page_title="Research Intelligence Agent", layout="wide")
st.title("🔬 Research Intelligence Agent (RIA)")
st.caption("Clean, chart-driven insights powered by LangGraph.")

if "ria_state" not in st.session_state:
    st.session_state.ria_state = initialize_state()
if "last_query" not in st.session_state:
    st.session_state.last_query = ""


def run_pipeline(query: str, base_state: dict | None = None) -> dict:
    start_state = initialize_state()
    if base_state:
        start_state.update(base_state)
    start_state["user_query"] = query or start_state.get("user_query", "")
    try:
        return graph_app.invoke(start_state)
    except Exception as e:
        # Surface pipeline errors instead of blank UI
        start_state["pipeline_error"] = str(e)
        events = start_state.get("events", [])
        events.append({"agent": "pipeline", "status": "error", "details": {"error": str(e)}})
        start_state["events"] = events
        return start_state


def build_agent_graph(events: list[dict]) -> str:
    """Return a Graphviz DOT string showing agent progression."""
    status_color = {
        "completed": "#10b981",
        "error": "#ef4444",
        "pending": "#f59e0b",
        "blocked": "#f97316",
        "skipped": "#9ca3af",
    }
    nodes = [
        ("intent", "Intent"),
        ("retrieval", "Retrieval"),
        ("analysis", "Analysis"),
        ("explanation", "Explanation"),
        ("followup", "Follow-up"),
    ]
    seen = {ev.get("agent"): ev for ev in events}

    dot_lines = ["digraph G {", 'rankdir=LR;', 'node [shape=box style="rounded,filled"];']
    for key, label in nodes:
        ev = seen.get(key, {})
        color = status_color.get(ev.get("status", "pending"), "#e5e7eb")
        dot_lines.append(f'{key} [label="{label}" fillcolor="{color}" color="#111827"];')
    dot_lines += ["intent -> retrieval -> analysis -> explanation -> followup;", "}"]
    return "\n".join(dot_lines)


with st.form("ria_form", clear_on_submit=False):
    user_query = st.text_area(
        "What should I analyze?",
        placeholder="e.g., Publication trends on quantum computing since 2018",
        height=80,
    )
    cols = st.columns([1, 1, 2])
    with cols[0]:
        st.write("Examples:")
        st.caption("• Growth of AI safety research\n• Author Demis Hassabis profile")
    submitted = cols[2].form_submit_button("Run Analysis", type="primary")

if submitted:
    if not user_query.strip():
        st.warning("Please enter a research question to begin.")
    else:
        with st.spinner("Running LangGraph workflow..."):
            st.session_state.last_query = user_query.strip()
            st.session_state.ria_state = run_pipeline(user_query.strip())


state = st.session_state.ria_state
retrieved = state.get("retrieved_data", {}) or {}
openalex_data = retrieved.get("openalex", [])
pubmed_data = retrieved.get("pubmed")
result = state.get("interpreted_result", {}) or {}
analysis = result.get("analysis") or result
retrieval_warning = state.get("retrieval_warning")
pipeline_error = state.get("pipeline_error")

if pipeline_error:
    st.error(f"Pipeline error: {pipeline_error}")

if retrieved or retrieval_warning or pipeline_error:
    st.subheader("Intent & Context")
    intent_cols = st.columns(3)
    intent_cols[0].metric("Detected Task", state.get("task", "N/A").replace("_", " ").title())
    intent_cols[1].metric("Topic", state.get("topic") or "Not captured")
    intent_cols[2].metric("Author", state.get("author") or "Not specified")

    st.divider()

    tabs = st.tabs(["Snapshot", "Visuals", "Explanation", "Agent trace", "Workflow"])

    with tabs[0]:
        if retrieval_warning:
            st.warning(retrieval_warning)
            if "author" in retrieval_warning.lower():
                author_hint = st.text_input(
                    "Provide author name to re-run author analysis",
                    value=state.get("author") or "",
                    key="missing_author_input",
                )
                if st.button("Re-run with this author", key="missing_author_rerun") and author_hint.strip():
                    state["author"] = author_hint.strip()
                    state["events"] = []
                    st.session_state.ria_state = run_pipeline(
                        st.session_state.last_query or author_hint.strip(),
                        base_state=state,
                    )
                    st.rerun()

        st.markdown("##### Retrieved Works (OpenAlex)")
        table_df = summarize_openalex_records(openalex_data)
        if retrieval_warning and not table_df.empty:
            st.warning(retrieval_warning)
        if not table_df.empty:
            st.dataframe(table_df, use_container_width=True, hide_index=True)
        else:
            st.info("No OpenAlex records were returned.")

        st.markdown("##### PubMed Status")
        if isinstance(pubmed_data, dict):
            st.warning("PubMed fetch did not succeed; continuing with OpenAlex data.")
            st.json(pubmed_data)
        elif pubmed_data:
            st.success(f"PubMed IDs retrieved: {len(pubmed_data)}")
            st.write(", ".join(pubmed_data[:10]) + (" ..." if len(pubmed_data) > 10 else ""))
        else:
            st.info("No PubMed IDs found for this query.")

    with tabs[1]:
        st.markdown("##### Publication Trend")
        trend_df = build_year_trend_df(openalex_data)
        if not trend_df.empty:
            line_chart = (
                alt.Chart(trend_df)
                .mark_line(point=True, color="#2563eb")
                .encode(
                    x=alt.X("Year:O", title="Publication Year"),
                    y=alt.Y("Publications:Q", title="Number of works"),
                    tooltip=["Year", "Publications"],
                )
            )
            area_chart = (
                alt.Chart(trend_df)
                .mark_area(
                    line={"color": "#2563eb", "strokeWidth": 2},
                    color=alt.Gradient(
                        gradient="linear",
                        stops=[{"color": "#2563eb", "offset": 0}, {"color": "#93c5fd", "offset": 1}],
                        x1=1,
                        y1=1,
                        x2=1,
                        y2=0,
                    ),
                )
                .encode(
                    x=alt.X("Year:O", title="Publication Year"),
                    y=alt.Y("Publications:Q", title="Number of works"),
                    tooltip=["Year", "Publications"],
                )
            )
            st.altair_chart(line_chart + area_chart, use_container_width=True)
            st.dataframe(trend_df.rename(columns={"Year": "Year", "Publications": "Works"}), use_container_width=True, hide_index=True)
        else:
            st.info("Not enough data to draw a trend.")

        st.markdown("##### Citations Trend")
        cite_df = build_citations_trend_df(openalex_data)
        if not cite_df.empty:
            cite_chart = (
                alt.Chart(cite_df)
                .mark_line(point=True, color="#f59e0b")
                .encode(
                    x=alt.X("Year:O", title="Publication Year"),
                    y=alt.Y("Citations:Q", title="Total citations"),
                    tooltip=["Year", "Citations"],
                )
            )
            st.altair_chart(cite_chart, use_container_width=True)
            st.dataframe(cite_df.rename(columns={"Year": "Year", "Citations": "Total Citations"}), use_container_width=True, hide_index=True)
        else:
            st.info("Not enough citation data to plot.")

        st.markdown("##### Top Venues")
        venue_df = build_top_venues_df(openalex_data)
        if not venue_df.empty:
            venue_chart = (
                alt.Chart(venue_df)
                .mark_bar(color="#10b981")
                .encode(
                    x=alt.X("Papers:Q"),
                    y=alt.Y("Venue:N", sort="-x"),
                    tooltip=["Venue", "Papers"],
                )
            )
            st.altair_chart(venue_chart, use_container_width=True)
        else:
            st.info("No venue information available.")

    with tabs[2]:
        st.markdown("##### Explainable Insight")
        explanation = result.get("explanation")
        if explanation:
            st.success(explanation)
        else:
            st.info("No explanation available for this task.")

        st.markdown("##### Quick highlights")
        summary_cols = st.columns(3)
        summary_cols[0].metric("OpenAlex works", len(openalex_data))
        summary_cols[1].metric("PubMed IDs", len(pubmed_data) if isinstance(pubmed_data, list) else 0)
        summary_cols[2].metric("Task", state.get("task", "n/a").replace("_", " ").title())

        if analysis:
            st.markdown("##### Under-the-hood Analysis")
            st.json(analysis)

    with tabs[3]:
        st.markdown("##### Agent trace")
        events = state.get("events", [])
        if not events:
            st.info("No agent events recorded yet.")
        else:
            timeline = []
            for ev in events:
                timeline.append(
                    {
                        "Agent": ev.get("agent", ""),
                        "Status": ev.get("status", ""),
                        "Details": ev.get("details", {}),
                    }
                )
            st.dataframe(timeline, use_container_width=True, hide_index=True)
            for ev in events:
                with st.expander(f"{ev.get('agent','agent')} • {ev.get('status','done')}"):
                    st.json(ev.get("details", {}))
        if pipeline_error:
            st.error(f"Pipeline error: {pipeline_error}")

    with tabs[4]:
        st.markdown("##### Workflow visualization")
        events = state.get("events", [])
        dot = build_agent_graph(events)
        st.graphviz_chart(dot, use_container_width=True)

    st.divider()

    st.subheader("Follow-up ideas")
    suggestions = state.get("suggested_options", [])
    if suggestions:
        cols = st.columns(min(len(suggestions), 3))
        for idx, option in enumerate(suggestions):
            with cols[idx % len(cols)]:
                if st.button(option, key=f"followup_{idx}"):
                    with st.spinner("Running follow-up..."):
                        followup_query = st.session_state.last_query or state.get("user_query", "")
                        if not followup_query.strip():
                            st.warning("No base query to run follow-up on.")
                        else:
                            state["last_action"] = "followup_selected"
                            st.session_state.last_query = followup_query
                            # steer intent via task hint, keep topic/author if present
                            if "author" in option.lower():
                                state["task"] = "author_analysis"
                            elif "institution" in option.lower():
                                state["task"] = "institution_analysis"
                            elif "trend" in option.lower():
                                state["task"] = "publication_trend"
                            else:
                                state["task"] = state.get("task")
                            # Clear old outputs before rerun
                            state["retrieved_data"] = None
                            state["interpreted_result"] = None
                            state["events"] = []
                            st.session_state.ria_state = run_pipeline(
                                followup_query, base_state=state
                            )
                            st.rerun()
    else:
        st.info("No follow-up suggestions available yet.")
else:
    st.info("Run an analysis to see visual insights, charts, and follow-ups.")
