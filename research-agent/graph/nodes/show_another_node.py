"""
graph/nodes/show_another_node.py

Show Another Node — single responsibility: advance the result_pointer
into the already-retrieved_docs list without re-querying ChromaDB.
"""

from graph.state import GraphState


def show_another_node(state: GraphState) -> GraphState:
    docs = state.get("retrieved_docs", [])
    pointer = state.get("result_pointer", 0)

    if not docs:
        state["final_action"] = "No previous search to page through. Try a new topic search first."
        return state

    pointer += 1
    if pointer >= len(docs):
        state["final_action"] = "No more results. Try a new search topic."
        state["result_pointer"] = pointer
        return state

    state["result_pointer"] = pointer
    r = docs[pointer]
    state["final_action"] = f"Next match: {r['faculty_name']}  (similarity: {r['score']})"
    return state
