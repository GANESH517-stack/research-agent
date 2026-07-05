"""
graph/nodes/confirmation_node.py

Confirmation Node — single responsibility: interpret the user's yes/no
reply to a pending action, and only THEN write to the JSON log.
This is the human-in-the-loop gate: nothing is persisted without it.
"""

from graph.state import GraphState
from utils.logger import save_confirmed_action


def confirmation_node(state: GraphState) -> GraphState:
    query = state.get("query", "").strip().lower()
    pending = state.get("pending_action")

    if not pending:
        state["final_action"] = "There's nothing pending to confirm right now."
        return state

    if query in {"yes", "y", "save"}:
        save_confirmed_action(pending)
        state["confirmation"] = True
        state["final_action"] = f"Saved: {pending['type']} recommendation logged to logs/recommendations.json."
        state["pending_action"] = None
        return state

    if query in {"no", "n", "don't save", "do not save"}:
        state["confirmation"] = False
        state["final_action"] = "Okay, not saved."
        state["pending_action"] = None
        return state

    state["final_action"] = "Please answer 'yes' or 'no' — do you want to save this recommendation?"
    return state
