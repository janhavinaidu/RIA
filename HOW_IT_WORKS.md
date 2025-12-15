## Research Intelligence Agent – How it works

### Flow at a glance
- **Streamlit UI (`app.py`)** collects the query, renders charts, explanations, agent trace, and follow-ups.
- **LangGraph pipeline (`graph/graph.py`)** stitches nodes for intent → retrieval → analysis → explanation → follow-up.
- **Agents (`agents/*.py`)** each do one job and append a lightweight event log to state.
- **Data clients (`services/*.py`)** fetch OpenAlex and PubMed data; helpers format records for display.

### Pipeline detail
1. **Intent** (`agents/intent_agent.py`): Classifies task (trend/author/institution), extracts topic/author, and records an event.
2. **Retrieval** (`agents/retrieval_agent.py`): Pulls OpenAlex works (and PubMed IDs when available), stores results, logs counts.
3. **Analysis** (`agents/analysis_agent.py`): Computes either publication trend stats or author profile summaries; writes interpreted result.
4. **Explanation** (`agents/explanation_agent.py`): Turns analysis into user-facing text while preserving raw analysis.
5. **Follow-up** (`agents/followup_agent.py`): Suggests next clicks; UI reruns the pipeline with the same query but a new task.

### UI highlights
- **Snapshot tab**: Clean table of OpenAlex works; PubMed status callout.
- **Visuals tab**: Altair area chart for yearly trend; bar chart for top venues.
- **Explanation tab**: Concise narrative plus quick metrics; raw analysis is expandable.
- **Agent trace tab**: Shows each agent’s details so you can see what happened step by step.
- **Follow-up chips**: Clicking reruns LangGraph with the preserved query and a new task; prior outputs are cleared before rerun.

### State keys
- `user_query`, `topic`, `task`, `author`
- `retrieved_data` (OpenAlex, PubMed), `interpreted_result` (analysis + explanation)
- `suggested_options`, `last_action`
- `events` (ordered list of agent logs for the trace tab)

### Running locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

### Customizing
- Add new agents/nodes in `graph/nodes.py` and wire them in `graph/graph.py`.
- Extend visuals by adding new helper transforms in `utils/helpers.py` and rendering in `app.py`.

