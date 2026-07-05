"""
graph/nodes/clarify_node.py

Clarification Node — single responsibility: ask the user to rephrase
when the Router couldn't confidently classify their intent.
"""

from graph.state import GraphState


def clarify_node(state: GraphState) -> GraphState:
    if state.get("should_end"):
        state["final_action"] = "Goodbye!"
        return state

    mode = state.get("mode", "student")
    if mode == "student":
        hint = (
            "I didn't quite catch that. Try things like:\n"
            "  - 'Who works on NLP?'\n"
            "  - 'Tell me about Dr. Rao'\n"
            "  - 'Suggest a project'"
        )
    else:
        hint = (
            "I didn't quite catch that. Try things like:\n"
            "  - 'What's trending in NLP?'\n"
            "  - 'Can Dr. Rao collaborate with Dr. Sharma?'\n"
            "  - 'What research areas are missing?'"
        )
    state["final_action"] = hint
    state["awaiting_clarification"] = True
    return state
