def initialize_state():
    return {
        "topic": None,
        "task": None,
        "author": None,               # for researcher-based queries
        "retrieved_data": None,
        "interpreted_result": None,
        "last_action": None,
        "suggested_options": [],
        "events": [],                 # ordered log of agent runs
        "retrieval_warning": None
    }
